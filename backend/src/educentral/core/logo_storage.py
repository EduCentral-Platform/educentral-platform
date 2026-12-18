"""Validación, recodificación segura (PNG/JPEG) y almacenamiento privado de logos."""

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID, uuid4

from PIL import Image, UnidentifiedImageError

from educentral.core.errors import AppError

Image.MAX_IMAGE_PIXELS = 16_000_000

_ALLOWED_FORMATS: dict[str, tuple[str, str]] = {
    "PNG": ("image/png", "png"),
    "JPEG": ("image/jpeg", "jpg"),
}


@dataclass(frozen=True)
class ProcessedLogo:
    """Logo ya decodificado y recodificado en servidor sin metadatos EXIF."""

    content: bytes
    content_type: str
    extension: str


class LogoStorageProtocol(Protocol):
    """Contrato de persistencia de logos por institución (local o S3 futuro)."""

    def save(self, institution_id: UUID, logo: ProcessedLogo) -> str: ...

    def load(self, institution_id: UUID, logo_ref: str) -> tuple[bytes, str] | None: ...

    def delete(self, institution_id: UUID, logo_ref: str) -> None: ...


def _invalid_logo(message: str) -> AppError:
    return AppError(
        status_code=422,
        code="INVALID_INPUT",
        message=message,
        details={"field": "file"},
    )


def validate_and_reencode_logo(raw: bytes, *, max_bytes: int) -> ProcessedLogo:
    """Valida tamaño y formato real (solo PNG/JPEG, sin SVG) y recodifica la imagen."""

    if not raw:
        raise _invalid_logo("El archivo de logo está vacío.")
    if len(raw) > max_bytes:
        raise _invalid_logo("El logo supera el tamaño máximo permitido de 2 MiB.")

    try:
        with Image.open(io.BytesIO(raw)) as img:
            fmt = (img.format or "").upper()
            if fmt not in _ALLOWED_FORMATS:
                raise _invalid_logo("Solo se permiten imágenes PNG o JPEG válidas.")
            img.load()
            content_type, extension = _ALLOWED_FORMATS[fmt]

            output = io.BytesIO()
            if fmt == "PNG":
                clean = (
                    img.convert("RGBA") if img.mode in {"RGBA", "LA", "P"} else img.convert("RGB")
                )
                clean.save(output, format="PNG", optimize=True)
            else:
                clean = img.convert("RGB")
                clean.save(output, format="JPEG", quality=90, optimize=True)
    except AppError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise _invalid_logo("El archivo enviado no es una imagen PNG o JPEG válida.") from exc

    encoded = output.getvalue()
    if len(encoded) > max_bytes:
        raise _invalid_logo("El logo recodificado supera el tamaño máximo permitido.")

    return ProcessedLogo(content=encoded, content_type=content_type, extension=extension)


class LocalLogoStorage:
    """Almacenamiento privado en disco por institución sin exposición pública."""

    def __init__(self, base_dir: Path | str) -> None:
        self._base_dir = Path(base_dir).resolve()

    def _safe_path(self, institution_id: UUID, logo_ref: str) -> Path | None:
        prefix = f"{institution_id}/"
        if not logo_ref.startswith(prefix) or ".." in logo_ref or "\\" in logo_ref:
            return None
        tenant_dir = (self._base_dir / str(institution_id)).resolve()
        candidate = (self._base_dir / logo_ref).resolve()
        if candidate.parent != tenant_dir:
            return None
        return candidate

    def save(self, institution_id: UUID, logo: ProcessedLogo) -> str:
        """Guarda el logo en la carpeta privada del tenant y devuelve ``logo_ref``."""

        tenant_dir = self._base_dir / str(institution_id)
        tenant_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid4().hex}.{logo.extension}"
        target = tenant_dir / filename
        target.write_bytes(logo.content)
        return f"{institution_id}/{filename}"

    def load(self, institution_id: UUID, logo_ref: str) -> tuple[bytes, str] | None:
        """Lee el logo del tenant si existe y pasa la validación de ruta."""

        target = self._safe_path(institution_id, logo_ref)
        if target is None or not target.is_file():
            return None
        ext = target.suffix.lower().lstrip(".")
        content_type = "image/png" if ext == "png" else "image/jpeg"
        return target.read_bytes(), content_type

    def delete(self, institution_id: UUID, logo_ref: str) -> None:
        """Elimina un logo anterior del tenant de forma segura."""

        target = self._safe_path(institution_id, logo_ref)
        if target is not None:
            target.unlink(missing_ok=True)
