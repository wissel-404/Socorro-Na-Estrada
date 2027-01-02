"""Modelos SQLAlchemy.

Todos os ficheiros de modelos já estão importados aqui, para que o Alembic e
os testes conheçam as tabelas. Cada pessoa só escreve no seu ficheiro.
"""

# Pedidos (Raquel)
from app.models import (  # noqa: F401
    vehicle,
    assistance_request,
    request_event,
    diagnosis,
    quote,
    assignment,
    qr_token,
    location_ping,
    review,
)
# Empresas (Ângela)
from app.models import (  # noqa: F401
    company,
    catalog,
    employee,
    company_service,
    availability,
    wallet,
    commission,
    company_document,
)
# Plataforma (Henrique)
from app.models import (  # noqa: F401
    session,
    notification,
    push_token,
    audit_log,
    payment,
    verification_code,
    complaint,
    report,
    sync_operation,
)
from app.models.user import User, UserRole, UserStatus  # noqa: F401
