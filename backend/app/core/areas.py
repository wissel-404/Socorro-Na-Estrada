"""Áreas que se podem ligar e desligar com ENABLED_AREAS (aba Áreas)."""

PROFILES: tuple[str, ...] = ("client", "employee", "company", "admin")

MODULES: tuple[str, ...] = (
    "vehicles",
    "requests",
    "quotes",
    "assignments",
    "qr",
    "history",
    "tracking",
    "reviews",
    "request_changes",
    "companies",
    "catalog",
    "services",
    "availability",
    "search",
    "wallet",
    "documents",
    "auth",
    "account_recovery",
    "notifications",
    "accounts_admin",
    "payments",
    "complaints",
    "reports",
    "sync",
    "assignment_optimization",
    "eta_ml",
)

ALL_AREAS: tuple[str, ...] = PROFILES + MODULES
