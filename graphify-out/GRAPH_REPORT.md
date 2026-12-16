# Graph Report - educentral-edu16  (2026-12-15)

## Corpus Check
- 65 files · ~21,401 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 13, .example 1, .ini 1)

## Summary
- 691 nodes · 1349 edges · 44 communities (26 shown, 18 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 132 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `08957da0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- seed.py
- Settings
- test_auth_api.py
- with
- errors.py
- routes/roles.py
- api
- App.tsx
- security.py
- EduCentral · Plataforma
- LoginRateLimiter
- AuthRepository
- package.json
- compilerOptions
- AuthService
- devDependencies
- domain/auth.py
- eslint.config.js
- auth_service.py
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- vite.config.ts
- .prettierrc.json
- main.py
- Backend de EduCentral
- 3. Fases de Implementación
- EDU-16 · Gestión de roles
- vitest
- Frontend de EduCentral
- educentral-api
- generate_request_id

## God Nodes (most connected - your core abstractions)
1. `Settings` - 32 edges
2. `AuthService` - 31 edges
3. `AppError` - 21 edges
4. `_InMemoryAuthRepository` - 21 edges
5. `RoleService` - 21 edges
6. `LoginRateLimiter` - 19 edges
7. `AuthRepository` - 18 edges
8. `get_auth_service()` - 18 edges
9. `login()` - 16 edges
10. `compilerOptions` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `CsrfTokenResponse`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/schemas/auth.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `ErrorResponse`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/schemas/auth.py

## Import Cycles
- None detected.

## Communities (44 total, 18 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.06
Nodes (22): get_app_settings(), get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me() (+14 more)

### Community 1 - "seed.py"
Cohesion: 0.07
Nodes (19): upgrade(), hash_password(), get_db_session(), set_tenant_context(), main(), seed_identity_demo(), SeedAccount, _upsert_institution() (+11 more)

### Community 2 - "Settings"
Cohesion: 0.06
Nodes (8): health(), HealthResponse, check_database(), _postgres_available(), database_ok(), test_health_returns_503_when_database_is_down(), service(), test_does_not_delegate_wider_or_restricted_permission()

### Community 3 - "test_auth_api.py"
Cohesion: 0.13
Nodes (14): InstitutionSummary, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository (+6 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.18
Nodes (6): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error()

### Community 6 - "routes/roles.py"
Cohesion: 0.15
Nodes (12): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+4 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "App.tsx"
Cohesion: 0.11
Nodes (22): @tanstack/react-query@^5.108.7, App(), fetchHealth(), Health, stack, formatPercent(), percentFormatter, queryClient (+14 more)

### Community 9 - "security.py"
Cohesion: 0.14
Nodes (8): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_opaque_token_and_sha256_digest()

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (20): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+12 more)

### Community 13 - "package.json"
Cohesion: 0.13
Nodes (19): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, recharts@^3.11.3, zod@^4.6.7, engines (+11 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AuthService"
Cohesion: 0.20
Nodes (3): IssuedSession, SessionProfile, AuthService

### Community 16 - "devDependencies"
Cohesion: 0.13
Nodes (15): devDependencies, eslint@^10.17.0, prettier@^3.10.3, tailwindcss@^4.3.5, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3 (+7 more)

### Community 17 - "domain/auth.py"
Cohesion: 0.12
Nodes (10): EffectiveGrant, extract_unique_permission_codes(), is_account_active(), is_session_live(), IssuedPreauthCsrf, select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active() (+2 more)

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "auth_service.py"
Cohesion: 0.13
Nodes (10): AppError, needs_password_rehash(), verify_dummy_password(), verify_password(), _auth_invalid_error(), _auth_required_error(), _csrf_invalid_error(), _utc_now() (+2 more)

### Community 20 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 21 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 22 - "modelo-datos-edu10.md"
Cohesion: 0.22
Nodes (8): Archivo analítico futuro, Arquitectura y transacciones, Contratos API, Decisiones pendientes, Diagrama ER, Diccionario por entidad, Indicadores del MVP, Restricciones y reglas de aplicación

### Community 23 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "main.py"
Cohesion: 0.24
Nodes (4): RequestIDMiddleware, create_app(), test_admin_manages_custom_roles_in_active_institution(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres()

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 311 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `routes/auth.py` to `test_auth_api.py`, `routes/roles.py`, `AuthRepository`, `AuthService`, `auth_service.py`, `main.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `routes/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06259780907668232 - nodes in this community are weakly interconnected._
- **Why does `AuthService` connect `AuthService` to `routes/auth.py`, `test_auth_api.py`, `routes/roles.py`, `security.py`, `LoginRateLimiter`, `AuthRepository`, `domain/auth.py`, `auth_service.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `AuthService` (e.g. with `get_csrf()` and `get_me()`) actually correct?**
  _`AuthService` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `seed.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0662004662004662 - nodes in this community are weakly interconnected._