# Backend de EduCentral

API REST en Python 3.12 con FastAPI, Pydantic, SQLAlchemy y Alembic. Las dependencias se gestionan con `uv` y se fijan en `uv.lock`.

## Comandos

```bash
uv sync
uv run alembic upgrade head
uv run python -m educentral.db.seed
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run uvicorn educentral.main:app --reload
```

## Endpoints de autenticación (HU-001 / EDU-14)

- `GET /api/v1/auth/csrf` — entrega token CSRF y cookie pre-auth (`__Host-preauth` en HTTPS).
- `POST /api/v1/auth/login` — valida Argon2id, crea sesión opaca server-side y emite cookie `HttpOnly` (`__Host-session` en HTTPS).
- `GET /api/v1/auth/me` — devuelve perfil, institución activa, membresías y permisos efectivos.
- `POST /api/v1/auth/logout` — revoca la sesión en servidor y expira la cookie.
- `POST /api/v1/auth/switch-institution` — cambia institución activa rotando sesión y token CSRF.

## Auditoría y aislamiento multiinstitución (EDU-21 / HT-003)

- `GET /api/v1/audit-events` — consulta eventos inmutables (`audit_log`) de la institución activa con filtros `action`, `entity_id`, `from`, `to` y paginación `limit`/`offset`. Requiere permiso `audit.read` (`institution` u `own`).
- Contrato completo, catálogo de eventos, índices y reglas de retención en [docs/plans/EDU-21-audit-and-isolation.md](../docs/plans/EDU-21-audit-and-isolation.md).

La documentación del contrato queda en `http://localhost:8000/docs`.
