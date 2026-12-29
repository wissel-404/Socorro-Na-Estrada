"""SQLAlchemy models are declared in this package.

Every model module must be imported here, so that Base.metadata (used by
Alembic and by the tests) knows all tables. Add one import per new model,
in the domain's own section.
"""

# Plataforma (Henrique)
from app.models.user import User, UserRole, UserStatus  # noqa: F401

# Pedidos (Raquel)

# Empresas (Ângela)
