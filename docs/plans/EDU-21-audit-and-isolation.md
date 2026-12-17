# EDU-21 (HT-003) — Esquema de Auditoría y Reglas de Aislamiento Multiinstitucional

Documento conjunto para **DATA** (esquema, índices, RLS, retención), **BACKEND** (guards, servicio append-only) y **FRONTEND** (contrato OpenAPI y ejemplos de consumo).

- **Historia:** HT-003 (`EDU-21` en Jira)
- **Rama:** `feat/EDU-21-tenant-audit`
- **Migración:** `backend/migrations/versions/0004_edu21_audit_and_rls.py` (`down_revision = 0003_edu15`)

---

## 1. Modelo de datos (`audit_log`)

Alineado con `static/edu10/modelo-oltp.sql` (EDU-10):

| Columna | Tipo | Restricción | Descripción |
| --- | --- | --- | --- |
| `id` | `uuid` | PK, `gen_random_uuid()` | Identificador único del evento |
| `institution_id` | `uuid` | FK → `institutions(id)`, nullable | Tenant del evento (`NULL` solo en eventos pre-auth como login fallido) |
| `actor_user_id` | `uuid` | FK → `users(id)`, nullable | Usuario que ejecutó la acción (`NULL` si no autenticado) |
| `action` | `text` | `NOT NULL`, `1..120` chars | Código estable de acción (ej. `auth.login`, `role.create`) |
| `entity_type` | `text` | `NOT NULL`, `1..80` chars | Tipo de entidad afectada (ej. `auth_session`, `role`, `institution`) |
| `entity_id` | `uuid` | nullable | ID polimórfico del recurso afectado |
| `result` | `text` | `IN ('success','denied','error')` | Resultado de la operación |
| `request_id` | `text` | `NOT NULL`, `1..64` chars | Correlación con `X-Request-Id` y logs |
| `metadata` | `jsonb` | `NULL` o `jsonb_typeof = 'object'` | Metadatos técnicos mínimos sanitizados (sin secretos ni PII) |
| `created_at` | `timestamptz` | `NOT NULL`, `DEFAULT now()` | Instante UTC de registro |

**FK compuesta:** `(institution_id, actor_user_id) REFERENCES memberships(institution_id, user_id)` (garantiza que un evento con institución y actor corresponda a una membresía real).

### Índices

- `audit_log_tenant_time_idx (institution_id, created_at DESC, id)` — paginación cronológica por tenant.
- `audit_log_request_idx (request_id)` — correlación de incidentes.
- `audit_log_entity_idx (institution_id, entity_id) WHERE entity_id IS NOT NULL` — filtro por recurso.
- `audit_log_action_idx (institution_id, action, created_at DESC)` — filtro por tipo de acción.

---

## 2. Inmutabilidad, RLS y retención

1. **Append-only (trigger PostgreSQL):** `audit_log_append_only` (`BEFORE UPDATE OR DELETE`) invoca `reject_history_mutation()`, lanzando `SQLSTATE 55000` (`Immutable history in audit_log`).
2. **Row-Level Security (RLS) habilitado y forzado:**
   - `SELECT`: `institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid`. Un tenant **nunca** puede leer eventos de otra institución ni eventos globales pre-auth (`institution_id IS NULL`).
   - `INSERT`: `institution_id IS NULL OR institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid`. Impide falsificar eventos en otro tenant.
3. **Minimización de PII y secretos:**
   - `domain/audit.py` ejecuta `sanitize_metadata()` recursivamente antes de persistir, descartando cualquier clave que contenga: `password`, `passwd`, `secret`, `token`, `cookie`, `authorization`, `hash`, `csrf`, `api_key`, `credential` o `session`.
   - El campo `metadata` no se expone en el contrato público `GET /api/v1/audit-events`.
   - En intentos fallidos de login no se almacena correo ni contraseña; solo `{"reason": "AUTH_INVALID" | "CSRF_INVALID" | "RATE_LIMITED"}`.
4. **Política de retención (ADR-002):**
   - Sin borrado automático en el MVP hasta completar la revisión jurídica (Ley 1581 de 2012). Los respaldos conservan la tabla íntegra y el archivado futuro se definirá en fase comercial.

---

## 3. Catálogo de eventos auditables

| Acción | `entity_type` | Resultados | Cuándo se emite |
| --- | --- | --- | --- |
| `auth.login` | `auth_session` | `success`, `denied` | Inicio de sesión exitoso o rechazado |
| `auth.logout` | `auth_session` | `success` | Cierre de sesión y revocación |
| `auth.switch_institution` | `institution` | `success`, `denied` | Cambio de institución activa o intento hacia institución ajena |
| `role.create` | `role` | `success` | Creación de rol personalizado |
| `role.update` | `role` | `success` | Modificación de rol o permisos |
| `role.deactivate` | `role` | `success` | Desactivación lógica de rol |

---

## 4. Reglas de aislamiento en Backend

- `institution_id` **siempre** se deriva de la sesión opaca en servidor (`get_tenant_context`), nunca del cuerpo o query del cliente.
- `get_tenant_context` fija `SET LOCAL app.institution_id` y valida `X-CSRF-Token` en todas las escrituras (`POST`, `PUT`, `PATCH`, `DELETE`).
- `TenantContext.ensure_same_tenant()` y las consultas con filtro por `institution_id` devuelven **`404 NOT_FOUND`** para IDs ajenos o fuera de alcance (no `403`, evitando enumeración).

---

## 5. Contrato OpenAPI para Frontend (`Alfredo`)

### `GET /api/v1/audit-events`

- **Autenticación:** cookie de sesión opaca (`__Host-session` en HTTPS).
- **Permiso:** `audit.read` (alcance `institution` para ver toda la institución, u `own` para ver únicamente los eventos propios).
- **Query params:**
  - `limit`: entero `1..100` (default `50`)
  - `offset`: entero `>= 0` (default `0`)
  - `action`: string opcional (ej. `auth.login`)
  - `entity_id`: UUID opcional
  - `from`: ISO 8601 datetime opcional (ej. `2026-12-01T00:00:00Z`)
  - `to`: ISO 8601 datetime opcional (`from <= to`)

**Ejemplo de respuesta `200 OK`:**

```json
{
  "items": [
    {
      "id": "5b1f0b12-9a3a-4b2c-8e1d-3c4d5e6f7a8b",
      "actor_user_id": "123e4567-e89b-12d3-a456-426614174000",
      "action": "role.create",
      "entity_type": "role",
      "entity_id": "9f20c1b7-2235-4aa2-a698-c09968dfc070",
      "result": "success",
      "request_id": "req_01hzx9a8b7c6d5e4",
      "created_at": "2026-12-17T11:50:12.345678Z"
    }
  ],
  "limit": 50,
  "offset": 0,
  "total": 1
}
```

**Errores posibles:** `401 AUTH_REQUIRED`, `403 INSTITUTION_REQUIRED`, `403 FORBIDDEN`, `422 INVALID_INPUT`, `500 INTERNAL_ERROR`.
