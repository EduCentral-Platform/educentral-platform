"""Healthcheck sin datos sensibles."""

from fastapi import APIRouter
from pydantic import BaseModel

from educentral import __version__

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Respuesta del estado del servicio."""

    status: str
    service: str
    version: str


@router.get("/health", response_model=HealthResponse, summary="Estado del servicio")
def health() -> HealthResponse:
    """Devuelve el estado básico de la API."""

    return HealthResponse(status="ok", service="educentral-api", version=__version__)
