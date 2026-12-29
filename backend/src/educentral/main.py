"""Punto de entrada de la API de EduCentral."""

from fastapi import FastAPI

from educentral import __version__
from educentral.api.routes.academics import router as academics_router
from educentral.api.routes.auth import router as auth_router
from educentral.api.routes.health import router as health_router
from educentral.api.routes.organization import router as organization_router
from educentral.api.routes.roles import router as roles_router
from educentral.api.routes.students import router as students_router
from educentral.config import Settings
from educentral.config import settings as default_settings
from educentral.core.errors import register_exception_handlers
from educentral.core.middleware import RequestIDMiddleware
from educentral.core.rate_limit import LoginRateLimiter


def create_app(app_settings: Settings | None = None) -> FastAPI:
    """Crea la aplicación y registra middlewares, errores y routers."""

    effective_settings = app_settings or default_settings
    app = FastAPI(
        title="EduCentral API",
        version=__version__,
        description="Contrato REST del MVP de EduCentral.",
    )
    app.state.settings = effective_settings
    app.state.login_rate_limiter = LoginRateLimiter(
        max_attempts=effective_settings.login_rate_limit_max_attempts,
        window_seconds=effective_settings.login_rate_limit_window_seconds,
    )

    app.add_middleware(RequestIDMiddleware)
    register_exception_handlers(app)

    app.include_router(health_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(roles_router, prefix="/api/v1")
    app.include_router(organization_router, prefix="/api/v1")
    app.include_router(academics_router, prefix="/api/v1")
    app.include_router(students_router, prefix="/api/v1")
    return app


app = create_app()
