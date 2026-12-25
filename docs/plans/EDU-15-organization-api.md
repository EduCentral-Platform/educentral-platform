# EDU-15 (HU-002) — API de Configuración Institucional, Sedes y Jornadas

Entrega **100 % Backend** sobre el esquema de datos entregado por Camila (`0003_edu15.py` y `models/organization.py`). No modifica migraciones Alembic, `seed.py` ni `frontend/`.

- **Historia:** HU-002 (`EDU-15` en Jira)
- **Rama:** `feat/EDU-15-organization-api`
- **Permisos (alineados con `0003_edu15` y `seed.py`):**
  - Lecturas (`GET`): `institution.read` (alcance `institution`).
  - Escrituras (`POST`, `PATCH`, `DELETE`): `institution.manage` (alcance `institution`) + cabecera `X-CSRF-Token`.

---

## Endpoints

| Método y ruta | Propósito | Códigos |
| --- | --- | --- |
| `GET /api/v1/institution` | Consultar institución activa y marca (`has_logo`, `version`) | `200`, `401`, `403`, `404` |
| `PATCH /api/v1/institution` | Actualizar `name`, `legal_name`, `nit`, `timezone` (IANA), `primary_color` con `expected_version` | `200`, `401`, `403`, `404`, `409`, `422` |
| `POST /api/v1/institution/logo` | Subir logo `multipart/form-data` (`file` PNG/JPEG ≤ 2 MiB, sin SVG, recodificado con Pillow) + `expected_version` | `200`, `401`, `403`, `404`, `409`, `422` |
| `GET /api/v1/institution/logo` | Descargar logo autenticado (`Cache-Control: private, no-store`) | `200`, `401`, `403`, `404` |
| `GET /api/v1/campuses` | Listar sedes (`status`, `limit`, `offset`) | `200`, `401`, `403`, `422` |
| `POST /api/v1/campuses` | Crear sede (`name`, `address`) | `201`, `401`, `403`, `409`, `422` |
| `GET /api/v1/campuses/{id}` | Consultar sede | `200`, `401`, `403`, `404` |
| `PATCH /api/v1/campuses/{id}` | Editar `name`, `address` o `status` | `200`, `401`, `403`, `404`, `409`, `422` |
| `DELETE /api/v1/campuses/{id}` | Desactivar lógicamente (`status = 'inactive'`) | `204`, `401`, `403`, `404` |
| `GET /api/v1/shifts` | Listar jornadas (`campus_id`, `status`, `limit`, `offset`) | `200`, `401`, `403`, `422` |
| `POST /api/v1/shifts` | Crear jornada (`campus_id`, `name`, `start_time`, `end_time`) | `201`, `401`, `403`, `404`, `409`, `422` |
| `GET /api/v1/shifts/{id}` | Consultar jornada | `200`, `401`, `403`, `404` |
| `PATCH /api/v1/shifts/{id}` | Editar `name`, `start_time`, `end_time` o `status` | `200`, `401`, `403`, `404`, `409`, `422` |
| `DELETE /api/v1/shifts/{id}` | Desactivar lógicamente (`status = 'inactive'`) | `204`, `401`, `403`, `404` |

### Notas para Frontend (Alfredo)
- `start_time` y `end_time` se devuelven en formato `HH:MM:SS` en hora local (sin conversión UTC).
- Al editar la institución o subir el logo, enviar siempre `expected_version` actual; si otro usuario editó antes, la API responde `409 VERSION_CONFLICT`.
- Los logos no tienen URL pública: se renderizan desde `GET /api/v1/institution/logo` cuando `has_logo === true`.
