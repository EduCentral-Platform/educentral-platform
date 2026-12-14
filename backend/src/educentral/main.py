"""Punto de entrada de la API de EduCentral."""

from fastapi import FastAPI

from educentral import __version__
from educentral.api.routes.health import router as health_router


def create_app() -> FastAPI:
    """Crea la aplicación y registra los routers."""

    app = FastAPI(
        title="EduCentral API",
        version=__version__,
        description="Contrato REST del MVP de EduCentral.",
    )
    app.include_router(health_router, prefix="/api/v1")
    return app


app = create_app()
