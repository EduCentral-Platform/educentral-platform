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

## Configuración institucional, sedes y jornadas (HU-002 / EDU-15)

- `GET, PATCH /api/v1/institution` y `GET, POST /api/v1/institution/logo` (PNG/JPEG ≤ 2 MiB recodificado en servidor, `expected_version`).
- `GET, POST /api/v1/campuses` y `GET, PATCH, DELETE /api/v1/campuses/{id}`.
- `GET, POST /api/v1/shifts` y `GET, PATCH, DELETE /api/v1/shifts/{id}`.
- Contrato completo en [docs/plans/EDU-15-organization-api.md](../docs/plans/EDU-15-organization-api.md).

La documentación del contrato queda en `http://localhost:8000/docs`.
