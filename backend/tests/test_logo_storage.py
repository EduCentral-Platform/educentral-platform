"""Pruebas unitarias de validación, recodificación y almacenamiento de logos (EDU-15)."""

import io
from pathlib import Path
from uuid import uuid4

import pytest
from PIL import Image

from educentral.core.errors import AppError
from educentral.core.logo_storage import LocalLogoStorage, validate_and_reencode_logo


def _make_image_bytes(fmt: str, *, mode: str = "RGB") -> bytes:
    buf = io.BytesIO()
    Image.new(mode, (16, 16), color=(15, 76, 129)).save(buf, format=fmt)
    return buf.getvalue()


def test_accepts_and_reencodes_png_and_jpeg() -> None:
    png_out = validate_and_reencode_logo(_make_image_bytes("PNG", mode="RGBA"), max_bytes=1024 * 64)
    assert png_out.content_type == "image/png"
    assert png_out.extension == "png"
    assert png_out.content.startswith(b"\x89PNG\r\n\x1a\n")

    jpg_out = validate_and_reencode_logo(_make_image_bytes("JPEG"), max_bytes=1024 * 64)
    assert jpg_out.content_type == "image/jpeg"
    assert jpg_out.extension == "jpg"
    assert jpg_out.content.startswith(b"\xff\xd8\xff")


@pytest.mark.parametrize(
    "payload",
    [
        b"",
        b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>",
        b"not-an-image",
        _make_image_bytes("GIF"),
        _make_image_bytes("PNG") + b"x" * 200_000,
    ],
)
def test_rejects_invalid_or_oversized_logos(payload: bytes) -> None:
    with pytest.raises(AppError) as exc:
        validate_and_reencode_logo(payload, max_bytes=50_000)
    assert exc.value.status_code == 422
    assert exc.value.code == "INVALID_INPUT"


def test_local_logo_storage_isolates_tenants_and_blocks_traversal(tmp_path: Path) -> None:
    storage = LocalLogoStorage(tmp_path)
    inst_a = uuid4()
    inst_b = uuid4()
    logo = validate_and_reencode_logo(_make_image_bytes("PNG"), max_bytes=1024 * 64)

    ref = storage.save(inst_a, logo)
    assert ref.startswith(f"{inst_a}/")

    loaded = storage.load(inst_a, ref)
    assert loaded is not None
    assert loaded[1] == "image/png"
    assert loaded[0] == logo.content

    assert storage.load(inst_b, ref) is None
    assert storage.load(inst_a, f"{inst_a}/../{inst_b}/x.png") is None
    assert storage.load(inst_a, "/etc/passwd") is None

    storage.delete(inst_a, ref)
    assert storage.load(inst_a, ref) is None
