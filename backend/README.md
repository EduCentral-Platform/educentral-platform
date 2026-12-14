# Backend de EduCentral

API REST en Python 3.12 con FastAPI, Pydantic, SQLAlchemy y Alembic. Las dependencias se gestionan con `uv` y se fijan en `uv.lock`.

## Comandos

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run uvicorn educentral.main:app --reload
```

La documentación del contrato queda en `http://localhost:8000/docs`.
