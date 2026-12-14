from sqlalchemy import create_engine, text

# psycopg lee los parámetros PGHOST, PGPORT, PGDATABASE, PGUSER y PGPASSWORD.
engine = create_engine(
    "postgresql+psycopg://",
    connect_args={"connect_timeout": 3},
    pool_pre_ping=True,
    pool_timeout=3,
)


def check_database() -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
