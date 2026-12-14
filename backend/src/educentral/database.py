"""Motor de SQLAlchemy y comprobación de conexión a PostgreSQL."""

from sqlalchemy import create_engine, text

from educentral.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"connect_timeout": 3},
    pool_pre_ping=True,
    pool_timeout=3,
)


def check_database() -> None:
    """Ejecuta una consulta mínima para verificar que la base responde."""

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
