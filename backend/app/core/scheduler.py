"""Tarefas periódicas dentro do processo da API (H01).

Como usar, num ficheiro de app/jobs/ (carregado automaticamente):

    @periodic(seconds=10, module="assignments")
    def expire_assignments(db: Session) -> None:
        ...

Cada tarefa recebe a sua própria sessão: commit no fim, rollback se der erro.
Os prazos têm de ficar na base de dados, para não se perderem num reinício.
Correr a API com um só worker, senão cada worker repete todas as tarefas.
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
    """Regista uma tarefa. Só corre se o `module` estiver em ENABLED_AREAS."""
    if module not in MODULES:
        raise ValueError(f"Módulo desconhecido: {module}")

    def decorator(function: JobFunction) -> JobFunction:
        _jobs.append(Job(function, seconds, module))
        return function

    return decorator


def run_job(job: Job) -> None:
    """Corre a tarefa uma vez. Um erro vai para o log e não impede as próximas."""
    try:
        with SessionLocal.begin() as db:
            job.function(db)
    except Exception as exc:
        # A mensagem pode ter dados pessoais: registar só o tipo.
        logger.error("job=%s erro %s", job.function.__name__, type(exc).__name__)


async def _loop(job: Job) -> None:
    while True:
        await asyncio.to_thread(run_job, job)
        await asyncio.sleep(job.seconds)


@asynccontextmanager
async def running_jobs() -> AsyncGenerator[None, None]:
    """Mantém as tarefas dos módulos activos a correr enquanto a API estiver ligada."""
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
