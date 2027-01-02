"""Registo de todos os routers (H01). Não se altera depois de 30/12.

Cada pessoa escreve os endpoints no seu ficheiro de endpoints/, que já está
registado aqui. Um módulo fora de ENABLED_AREAS não é registado: dá 404.
"""

from collections.abc import Collection
from importlib import import_module

from fastapi import APIRouter

from app.core.config import settings

# Módulo -> ficheiros em app/api/v1/endpoints/
ENDPOINT_FILES: dict[str, tuple[str, ...]] = {
    "vehicles": ("vehicles",),
    "requests": ("assistance_requests", "request_closure"),
    "quotes": ("quotes",),
    "assignments": ("assignments",),
    "qr": ("qr",),
    "history": ("request_history",),
    "tracking": ("tracking",),
    "reviews": ("reviews",),
    "request_changes": ("request_changes",),
    "companies": ("companies", "employees"),
    "catalog": ("catalog",),
    "services": ("company_services",),
    "availability": ("availability",),
    "search": ("search",),
    "wallet": ("wallet", "admin_commissions"),
    "documents": ("company_documents", "admin_companies"),
    "auth": ("auth", "users"),
    "account_recovery": ("account_recovery",),
    "notifications": ("notifications", "realtime"),
    "accounts_admin": ("admin_users", "admin_audit"),
    "payments": ("payments",),
    "complaints": ("complaints", "admin_complaints"),
    "reports": ("reports",),
    "sync": ("sync",),
}


def build_api_router(enabled_areas: Collection[str]) -> APIRouter:
    """Monta o router da v1 só com os endpoints dos módulos activos."""
    router = APIRouter()

    @router.get("/health", tags=["System"])
    async def health() -> dict[str, str]:
        """Indica se a API está disponível."""
        return {"status": "ok"}

    for module, files in ENDPOINT_FILES.items():
        if module in enabled_areas:
            for file in files:
                router.include_router(
                    import_module(f"app.api.v1.endpoints.{file}").router
                )
    return router


api_router = build_api_router(settings.enabled_areas)
