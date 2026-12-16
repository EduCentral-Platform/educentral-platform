"""Middleware HTTP para trazabilidad con request_id."""

from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

REQUEST_ID_HEADER = "X-Request-Id"


def generate_request_id() -> str:
    """Genera un identificador corto y único para correlación de logs y errores."""

    return f"req_{uuid4().hex[:16]}"


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Propaga o genera X-Request-Id en cada solicitud HTTP."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        incoming = request.headers.get(REQUEST_ID_HEADER, "").strip()
        request_id = incoming[:64] if incoming else generate_request_id()
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers[REQUEST_ID_HEADER] = request_id
        return response
