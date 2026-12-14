"""Healthcheck sin datos sensibles: verifica API y PostgreSQL."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from educentral import __version__
from educentral.database import check_database

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Respuesta del estado del servicio."""

    status: str
    service: str
    version: str


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Estado del servicio",
    responses={503: {"description": "PostgreSQL no disponible"}},
)
def health() -> HealthResponse:
    """Devuelve el estado básico de la API si la base responde."""

    try:
        check_database()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="PostgreSQL no disponible") from exc

    return HealthResponse(status="ok", service="educentral-api", version=__version__)
