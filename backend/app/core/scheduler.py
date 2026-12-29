"""Periodic jobs inside the API process (H01).

Usage, in a file of app/jobs/ (loaded automatically):

    @periodic(seconds=10, module="assignments")
    def expire_assignments(db: Session) -> None:
        ...

The job receives its own session, committed at the end or rolled back on
error. Deadlines must live in the database, so a restart loses nothing.
Run the API with a single worker: each worker would run every job.
"""

import asyncio
import logging
import pkgutil
from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from importlib import import_module

from sqlalchemy.orm import Session

import app.jobs
from app.core.areas import MODULES
from app.core.config import settings
from app.db.session import SessionLocal

logger = logging.getLogger("hawraf.jobs")

JobFunction = Callable[[Session], None]


@dataclass(frozen=True)
class Job:
    function: JobFunction
    seconds: float
    module: str


_jobs: list[Job] = []


def periodic(seconds: float, module: str) -> Callable[[JobFunction], JobFunction]:
    """Register a job. It only runs if `module` is in ENABLED_AREAS."""
    if module not in MODULES:
        raise ValueError(f"Módulo desconhecido: {module}")

    def decorator(function: JobFunction) -> JobFunction:
        _jobs.append(Job(function, seconds, module))
        return function

    return decorator


def run_job(job: Job) -> None:
    """Run a job once. An error is logged and does not stop later runs."""
    try:
        with SessionLocal.begin() as db:
            job.function(db)
    except Exception as exc:
        # The message can hold personal data: log only the type.
        logger.error("job=%s erro %s", job.function.__name__, type(exc).__name__)


async def _loop(job: Job) -> None:
    while True:
        await asyncio.to_thread(run_job, job)
        await asyncio.sleep(job.seconds)


@asynccontextmanager
async def running_jobs() -> AsyncGenerator[None, None]:
    """Run the jobs of the enabled modules while the API is up."""
    tasks = []
    if settings.scheduler_enabled:
        for info in pkgutil.iter_modules(app.jobs.__path__):
            import_module(f"app.jobs.{info.name}")
        tasks = [
            asyncio.create_task(_loop(job))
            for job in _jobs
            if job.module in settings.enabled_areas
        ]
    try:
        yield
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
