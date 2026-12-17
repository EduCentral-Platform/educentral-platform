"""Middleware HTTP para trazabilidad con request_id y contexto asíncrono."""

from contextvars import ContextVar
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

REQUEST_ID_HEADER = "X-Request-Id"

_request_id_ctx: ContextVar[str | None] = ContextVar("educentral_request_id", default=None)


def generate_request_id() -> str:
    """Genera un identificador corto y único para correlación de logs y errores."""

    return f"req_{uuid4().hex[:16]}"


def get_current_request_id() -> str:
    """Devuelve el request_id activo de la solicitud o genera uno de respaldo."""

    current = _request_id_ctx.get()
    if current:
        return current
    return generate_request_id()


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Propaga o genera X-Request-Id en cada solicitud HTTP."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        incoming = request.headers.get(REQUEST_ID_HEADER, "").strip()
        request_id = incoming[:64] if incoming else generate_request_id()
        request.state.request_id = request_id
        token = _request_id_ctx.set(request_id)
        try:
            response = await call_next(request)
        finally:
            _request_id_ctx.reset(token)
        response.headers[REQUEST_ID_HEADER] = request_id
        return response
