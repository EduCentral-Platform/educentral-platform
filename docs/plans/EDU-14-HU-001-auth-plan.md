# Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

- **Historia:** HU-001 (`EDU-14` en Jira)
- **Rama:** `feat/EDU-14-auth`
- **Dependencias:** HT-002 (`EDU-12`, completada en `main`)
- **Estimación:** 5 SP · Prioridad: Must · Sprint 2
- **Fuentes normativas:**
  - `documentation_educentral_platform/docs/arranque/estandares.md`
  - `documentation_educentral_platform/docs/arranque/adr-001-arquitectura.md`
  - `documentation_educentral_platform/docs/arranque/adr-002-base-datos.md`
  - `documentation_educentral_platform/docs/ingenieria/modelo-datos-edu10.md`
  - `documentation_educentral_platform/static/edu10/modelo-oltp.sql`
  - `documentation_educentral_platform/static/edu10/openapi.yaml`
  - `CONTRIBUTING.md`

---

## 1. Objetivo y Criterios de Aceptación

**Objetivo:** Permitir que un usuario inicie sesión con correo y contraseña, mantenga una sesión opaca revocable en servidor con cookies seguras y protección CSRF, consulte su contexto de sesión (`/auth/me`), cambie de institución activa cuando tenga múltiples membresías y cierre sesión revocando el registro en base de datos.

**Criterios de aceptación (HU-001 + RNF04 + CP01 + CP24):**
1. Credenciales válidas autentican al usuario, crean una sesión opaca server-side y devuelven `200` con el perfil (`Me`) y cookie de sesión segura.
2. Credenciales inválidas (correo inexistente o contraseña incorrecta) devuelven `401` con código estable `AUTH_INVALID` y mensaje genérico (`"Las credenciales no son válidas."`), sin revelar si el correo existe.
3. Cuentas inactivas (`inactive`), bloqueadas (`locked`) o sin membresía activa en una institución activa son rechazadas con el mismo error genérico (`401 AUTH_INVALID`).
4. El cierre de sesión (`POST /api/v1/auth/logout`) revoca la sesión en servidor (`revoked_at`), expira la cookie en el navegador y devuelve `204`; cualquier uso posterior de esa cookie devuelve `401 AUTH_REQUIRED`.
5. Contraseñas hasheadas con **Argon2id**; tokens de sesión y CSRF almacenados únicamente como hash SHA-256 de 32 bytes (`bytea`), nunca en texto plano ni en `localStorage`.
6. Cookies `HttpOnly`, `SameSite=Lax`, `Path=/` y `Secure` (usando prefijo `__Host-` en HTTPS; en desarrollo local HTTP se documenta la bandera configurable `COOKIE_SECURE=false` con nombres de desarrollo para no romper navegadores locales sin TLS).
7. Protección **CSRF** obligatoria en todas las escrituras (`X-CSRF-Token` contra `GET /api/v1/auth/csrf` pre-auth o token ligado a la sesión activa); fallo devuelve `403 CSRF_INVALID`.
8. **Rate limit** en `POST /api/v1/auth/login` que devuelve `429 RATE_LIMITED` con cabecera `Retry-After`.
9. Formato de error uniforme en toda la API: `{code, message, details, request_id}` en español y `snake_case`.

---

## 2. Hallazgo previo importante (Modelo de datos)

El archivo `modelo-oltp.sql` actualmente en la raíz de `educentral-platform` corresponde a una versión anterior con índices inconsistentes (por ejemplo, referencias a `permission_id` en tablas que no tienen esa columna).

**Decisión del plan:** La migración Alembic de `EDU-14` se basará estrictamente en la especificación vigente de `documentation_educentral_platform/static/edu10/modelo-oltp.sql` y `openapi.yaml` (EDU-10), que define:
- `institutions`, `users`, `permissions`, `memberships`, `roles`, `role_permissions`, `membership_roles` y `auth_sessions` (`token_hash bytea`, `csrf_hash bytea`, `active_institution_id`, `expires_at`, `revoked_at`).

---

## 3. Fases de Implementación

### Fase 1 — Dependencias, configuración y núcleo transversal (Backend)

1. **Dependencias (`backend/pyproject.toml` + `backend/uv.lock`):**
   - Agregar `argon2-cffi` (hashing Argon2id) y `email-validator` (validación `EmailStr` de Pydantic).
   - Actualizar `uv.lock` con `uv lock` / `uv sync`.
2. **Configuración (`backend/src/educentral/config.py` y `.env.example`):**
   - Añadir parámetros con defaults seguros:
     - `session_ttl_seconds` (ej. `28800` = 8 horas).
     - `cookie_secure` (`True` por defecto fuera de `local`, configurable por entorno).
     - `login_rate_limit_max_attempts` (ej. `5`) y `login_rate_limit_window_seconds` (ej. `300`).
3. **Observabilidad y errores estándar (`backend/src/educentral/core/`):**
   - `core/middleware.py`: `RequestIDMiddleware` que genera/propaga `X-Request-Id` y lo adjunta a `request.state.request_id`.
   - `core/errors.py`: excepción de aplicación `AppError(status_code, code, message, details, headers)` y handlers globales para `AppError`, `RequestValidationError` (`422 INVALID_INPUT`) y `Exception` (`500 INTERNAL_ERROR` sin traza).
   - `core/security.py`:
     - Hashing y verificación con `argon2.PasswordHasher` (Argon2id) + verificación dummy ante correo inexistente para mitigar enumeración por tiempo.
     - Generación de tokens opacos (`secrets.token_urlsafe(32)`), digest SHA-256 (`32 bytes`) y comparación en tiempo constante (`hmac.compare_digest`).
     - Firma/validación del token CSRF pre-auth (`__Host-preauth` / cookie de desarrollo) y de sesión (`__Host-session`).
   - `core/rate_limit.py`: limitador de ventana deslizante para `POST /api/v1/auth/login` por clave `(client_ip, email_normalizado)`, con respuesta `429 RATE_LIMITED` + `Retry-After`.

### Fase 2 — Base de datos, migración Alembic y seed sintético

1. **Modelos SQLAlchemy 2.0 (`backend/src/educentral/models/`):**
   - `base.py`: `DeclarativeBase` con convenciones de nombres (`naming_convention`) y `SessionLocal` en `database.py`.
   - `identity.py`: modelos ORM para `Institution`, `User`, `Permission`, `Membership`, `Role`, `RolePermission`, `MembershipRole` y `AuthSession`.
2. **Migración Alembic (`backend/migrations/versions/0002_identity_and_auth.py`):**
   - Habilitar extensiones `citext` y `btree_gist` (`CREATE EXTENSION IF NOT EXISTS ...`).
   - Crear las 8 tablas de identidad/RBAC/sesión con claves primarias compuestas `(institution_id, id)`, claves foráneas compuestas, `CHECK` constraints de estados y longitud de hashes (`octet_length = 32`), e índices (`memberships_user_idx`, `role_permissions_code_idx`, `membership_roles_role_idx`, `auth_sessions_live_user_idx`, `auth_sessions_expiry_idx`).
   - Configurar RLS en las tablas tenant-scoped según ADR-002 (y helper de contexto `SET LOCAL app.institution_id` en la sesión DB cuando exista institución activa).
   - Implementar `downgrade()` limpio y verificar `alembic upgrade head` desde base de datos vacía.
3. **Seed sintético idempotente (`backend/src/educentral/db/seed.py`):**
   - Crear datos 100 % sintéticos (nunca reales) para pruebas y demo local:
     - 2 instituciones activas (`colegio-norte`, `colegio-sur`) para soporte multi-tenant.
     - Catálogo inicial de permisos base y roles de sistema (`admin`, `teacher`).
     - Usuarios sintéticos: admin activo en 1 institución, usuario activo con membresía en 2 instituciones (para probar `switch-institution`), usuario con estado `inactive` y usuario con estado `locked`.

### Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

Siguiendo estrictamente **Layered Architecture** (reglas de negocio y autorización en dominio/servicios, nunca en routers ni en React):

1. **Repositorios (`backend/src/educentral/repositories/auth_repository.py`):**
   - Consultas parametrizadas SQLAlchemy para obtener usuario por email (`citext`), membresías activas en instituciones activas, roles y permisos efectivos (`effective_grants`), insertar/buscar/revocar/rotar registros en `auth_sessions`.
2. **Dominio (`backend/src/educentral/domain/auth.py`):**
   - Entidades/DTOs de dominio (`AuthenticatedContext`, `EffectiveGrant`, `LoginOutcome`).
   - Reglas puras: validación de cuenta activa, resolución de institución activa inicial, verificación de vigencia y no revocación de sesión.
3. **Servicio (`backend/src/educentral/services/auth_service.py`):**
   - `issue_csrf(session_ctx)`: emite token CSRF pre-auth (con cookie pre-auth) o devuelve/rota el CSRF de la sesión activa.
   - `login(email, password, csrf_header, preauth_cookie, client_ip)`: valida CSRF -> verifica rate limit -> verifica credenciales Argon2id (con dummy hash si no existe) -> valida cuenta y membresía activa -> crea `auth_sessions` -> resuelve `Me` y cookie de sesión.
   - `get_me(session_token)`: valida sesión vigente, no revocada, usuario activo y membresía activa -> devuelve `Me`.
   - `logout(session_token, csrf_header)`: valida sesión y CSRF -> marca `revoked_at = now()` -> ordena expirar cookie.
   - `switch_institution(session_token, csrf_header, institution_id)`: valida sesión, CSRF y membresía activa en `institution_id` (`404 NOT_FOUND` si no pertenece o está inactiva) -> revoca sesión anterior y emite nueva sesión rotada con nuevo `token_hash` y `csrf_hash` -> devuelve `Me`.
4. **Esquemas Pydantic y Routers (`backend/src/educentral/api/`):**
   - `schemas/auth.py`: `CsrfTokenResponse`, `LoginRequest`, `SwitchInstitutionRequest`, `MyInstitutionResponse`, `GrantResponse`, `MeResponse`, `ErrorResponse` (exactamente alineados con `openapi.yaml`).
   - `deps.py`: `get_db`, `get_current_session`, `require_csrf`.
   - `routes/auth.py`:
     - `GET /api/v1/auth/csrf` (`200`)
     - `POST /api/v1/auth/login` (`200`, `401`, `403`, `422`, `429`)
     - `GET /api/v1/auth/me` (`200`, `401`, `403`)
     - `POST /api/v1/auth/logout` (`204`, `401`, `403`)
     - `POST /api/v1/auth/switch-institution` (`200`, `401`, `403`, `404`, `422`)
   - Registrar el router en `backend/src/educentral/main.py` y verificar `/openapi.json`.

### Fase 4 — Frontend (React + TypeScript + Tailwind + TanStack Query + RHF + Zod)

1. **Cliente HTTP y manejo de CSRF (`frontend/src/lib/api.ts`):**
   - Wrapper tipado sobre `fetch` con `credentials: 'same-origin'`.
   - Almacenamiento del `csrf_token` exclusivamente en memoria (nunca en `localStorage` ni `sessionStorage`).
   - Envío automático de `X-CSRF-Token` en métodos mutables (`POST`, `PUT`, `PATCH`, `DELETE`).
   - Parseo de errores estándar `{code, message, details, request_id}` a una clase `ApiClientError`.
2. **Módulo de autenticación (`frontend/src/features/auth/`):**
   - `types.ts`: tipos `CsrfToken`, `LoginPayload`, `Me`, `MyInstitution`, `Grant`, `ApiError`.
   - `api.ts`: funciones `getCsrfToken`, `login`, `getMe`, `logout`, `switchInstitution`.
   - `AuthContext.tsx` / `useAuth.ts`: integración con TanStack Query (`['auth', 'me']`), inicialización de sesión al cargar la app, manejo de sesión expirada (`401 AUTH_REQUIRED`) y limpieza total de caché al hacer logout.
3. **Pantallas y componentes UI (`frontend/src/features/auth/components/`):**
   - `LoginPage.tsx`:
     - Formulario con **React Hook Form + Zod** (validación de correo y contraseña obligatoria).
     - Iconografía vectorial limpia (sin emojis), diseño responsive desde `360px` (RNF01) y accesible (labels explícitos, `aria-invalid`, `role="alert"`, foco visible y navegación por teclado — RNF12 / CP26).
     - Estados: carga (`isPending`), error genérico (`AUTH_INVALID`), límite de intentos (`RATE_LIMITED` con tiempo de espera), sesión expirada.
   - `AuthenticatedShell.tsx`:
     - Vista autenticada base tras iniciar sesión: muestra usuario, institución activa, selector de institución (cuando el usuario tiene >1 membresía activa), resumen de permisos efectivos y botón de **Cerrar sesión**.
   - Integración en `frontend/src/App.tsx`: renderizado condicional según estado de autenticación (loading -> `LoginPage` si no autenticado -> `AuthenticatedShell` si autenticado).

### Fase 5 — Pruebas, Calidad y Evidencia (DoD)

1. **Pruebas Backend (`backend/tests/`):**
   - Unitarias (`test_auth_security.py`, `test_auth_domain.py`): Argon2id, hashing SHA-256 de 32 bytes, reglas de estado de cuenta y expiración.
   - Integración con PostgreSQL real (`test_auth_api.py`):
     - **CP01:** login válido (`200` + cookie `HttpOnly`/`SameSite=Lax`), contraseña inválida (`401 AUTH_INVALID`), correo inexistente (`401 AUTH_INVALID` idéntico), usuario inactivo/bloqueado (`401 AUTH_INVALID`), consulta `/auth/me`, logout (`204` + cookie expirada) y rechazo posterior de la cookie revocada (`401 AUTH_REQUIRED`).
     - **CP24:** escritura sin `X-CSRF-Token` o con token inválido (`403 CSRF_INVALID`), sesión expirada (`401 AUTH_REQUIRED`), exceder intentos de login (`429 RATE_LIMITED` + `Retry-After`).
     - Cambio de institución (`switch-institution`): rotación de cookie/sesión y rechazo `404 NOT_FOUND` para institución ajena.
     - Verificación de migración Alembic desde base vacía y seed idempotente.
2. **Pruebas Frontend (`frontend/src/features/auth/*.test.tsx`):**
   - Validación de formulario con Zod, renderizado de error genérico (`401`) y rate limit (`429`), flujo de login -> vista autenticada -> logout, verificación de que no se escribe ningún token en `localStorage`.
3. **Quality Gates obligatorios antes del PR:**
   - `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest`
   - `cd frontend && npm run lint && npm run format:check && npm run test && npm run build`
   - `docker compose up --build --wait` y prueba end-to-end contra `http://127.0.0.1:5173`.
4. **Documentación y PR:**
   - Actualizar `README.md` / `backend/README.md` con instrucciones del seed sintético y variables de entorno nuevas.
   - Commits en inglés con Conventional Commits (`feat(EDU-14): ...`, `test(EDU-14): ...`, `docs(EDU-14): ...`).
   - Abrir PR en español siguiendo `.github/pull_request_template.md`, adjuntando evidencia sanitizada de CP01 y CP24.

---

## 4. Checklist de Seguimiento

- [x] Rama `feat/EDU-14-auth` creada desde `main`
- [x] Plan de acción documentado en la rama
- [ ] Fase 1: Dependencias, configuración, middleware `request_id`, errores estándar, seguridad Argon2id/CSRF y rate limit
- [ ] Fase 2: Modelos SQLAlchemy, migración Alembic `0002_identity_and_auth` y seed sintético
- [ ] Fase 3: Repositorios, dominio, servicio y routers `/api/v1/auth/*`
- [ ] Fase 4: Cliente API, contexto de sesión, `LoginPage` y shell autenticado con logout
- [ ] Fase 5: Pruebas CP01/CP24 (pytest + Vitest), verificación Docker Compose y PR en español
