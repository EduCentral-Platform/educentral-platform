"""Motor de SQLAlchemy, factoría de sesiones y contexto multiinstitucional."""

from collections.abc import Generator
from uuid import UUID

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from educentral.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"connect_timeout": 3},
    pool_pre_ping=True,
    pool_timeout=3,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def check_database() -> None:
    """Ejecuta una consulta mínima para verificar que la base responde."""

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def get_db_session() -> Generator[Session, None, None]:
    """Provee una sesión transaccional de SQLAlchemy por solicitud."""

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def set_tenant_context(db: Session, institution_id: UUID) -> None:
    """Configura app.institution_id en la transacción actual para políticas RLS."""

    db.execute(
        text("SELECT set_config('app.institution_id', :institution_id, true)"),
        {"institution_id": str(institution_id)},
    )
