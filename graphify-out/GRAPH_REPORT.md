# Graph Report - educentral-platform  (2026-12-17)

## Corpus Check
- 101 files · ~33,284 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 882 nodes · 1847 edges · 58 communities (34 shown, 24 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 132 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fc8074e9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- auth_repository.py
- test_auth_postgres_integration.py
- Settings
- with
- errors.py
- routes/roles.py
- api
- RolesPanel.tsx
- auth_service.py
- EduCentral · Plataforma
- LoginRateLimiter
- auth_repository.py
- dependencies
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- domain/auth.py
- AttendanceReviewPage.tsx
- MemberDialog.tsx
- react
- pull_request_template.md
- modelo-datos-edu10.md
- LoginForm.tsx
- .prettierrc.json
- HomePage.tsx
- Backend de EduCentral
- sqlalchemy
- EDU-16 · Gestión de roles
- LoginPage.tsx
- Frontend de EduCentral
- vite-env.d.ts
- educentral-api
- .switch_institution
- database.py
- vite.config.ts
- vitest
- LoginForm.tsx
- seed.py
- models/__init__.py
- health.py
- sqlalchemy
- main.py
- 3. Fases de Implementación
- seed_organization.py
- generate_request_id
- tailwindcss@^4.3.5

## God Nodes (most connected - your core abstractions)
1. `Settings` - 32 edges
2. `AuthService` - 31 edges
3. `isApiError()` - 22 edges
4. `_InMemoryAuthRepository` - 21 edges
5. `AppError` - 20 edges
6. `RoleService` - 20 edges
7. `LoginRateLimiter` - 19 edges
8. `AuthRepository` - 18 edges
9. `get_auth_service()` - 18 edges
10. `Base` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Membership`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py

## Import Cycles
- None detected.

## Communities (58 total, 24 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.15
Nodes (9): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MeResponse, MyInstitutionResponse, SwitchInstitutionRequest, SessionProfile (+1 more)

### Community 1 - "auth_repository.py"
Cohesion: 0.16
Nodes (8): AuthSession, Institution, MembershipRole, Permission, Role, RolePermission, User, Fase 2 — Base de datos, migración Alembic y seed sintético

### Community 2 - "test_auth_postgres_integration.py"
Cohesion: 0.09
Nodes (12): database_ok(), test_health_returns_503_when_database_is_down(), campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity() (+4 more)

### Community 3 - "Settings"
Cohesion: 0.13
Nodes (14): InstitutionSummary, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository (+6 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.18
Nodes (6): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error()

### Community 6 - "routes/roles.py"
Cohesion: 0.13
Nodes (13): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+5 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "RolesPanel.tsx"
Cohesion: 0.09
Nodes (27): App(), Layout(), NavItem, navItems, NotFoundPage(), HomePage(), stack, useHealthQuery() (+19 more)

### Community 9 - "auth_service.py"
Cohesion: 0.13
Nodes (9): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), IssuedPreauthCsrf, test_csrf_derivation_is_deterministic_and_bound_to_secret() (+1 more)

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (20): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+12 more)

### Community 13 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+5 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.11
Nodes (39): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+31 more)

### Community 16 - "package.json"
Cohesion: 0.12
Nodes (16): prettier@^3.10.3, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3, engines, node, name (+8 more)

### Community 17 - "domain/auth.py"
Cohesion: 0.14
Nodes (9): EffectiveGrant, extract_unique_permission_codes(), is_account_active(), is_session_live(), select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active(), test_is_session_live() (+1 more)

### Community 18 - "AttendanceReviewPage.tsx"
Cohesion: 0.17
Nodes (15): devDependencies, eslint@^10.17.0, eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0 (+7 more)

### Community 19 - "MemberDialog.tsx"
Cohesion: 0.15
Nodes (9): hash_password(), needs_password_rehash(), verify_dummy_password(), verify_password(), IssuedSession, _auth_invalid_error(), _utc_now(), test_argon2id_hash_and_verify() (+1 more)

### Community 20 - "react"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 21 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 22 - "modelo-datos-edu10.md"
Cohesion: 0.22
Nodes (8): Archivo analítico futuro, Arquitectura y transacciones, Contratos API, Decisiones pendientes, Diagrama ER, Diccionario por entidad, Indicadores del MVP, Restricciones y reglas de aplicación

### Community 23 - "LoginForm.tsx"
Cohesion: 0.06
Nodes (54): getHealth(), Health, DialogProps, MemberDialog(), run(), RegistrationForm(), registrationSchema, RolesForm() (+46 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "HomePage.tsx"
Cohesion: 0.15
Nodes (5): get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), get_db_session()

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "sqlalchemy"
Cohesion: 0.22
Nodes (8): get_app_settings(), _clear_cookie(), get_csrf(), get_me(), login(), logout(), _set_cookie(), switch_institution()

### Community 30 - "LoginPage.tsx"
Cohesion: 0.15
Nodes (3): get_role_service(), Settings, AuthService

### Community 42 - "database.py"
Cohesion: 0.14
Nodes (3): set_tenant_context(), test_admin_manages_custom_roles_in_active_institution(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres()

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 45 - "LoginForm.tsx"
Cohesion: 0.18
Nodes (11): login(), loginErrors, loginSchema, Login, LoginError, LoginFormProps, LoginResult, LoginValues (+3 more)

### Community 46 - "seed.py"
Cohesion: 0.21
Nodes (6): main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), Membership

### Community 47 - "models/__init__.py"
Cohesion: 0.27
Nodes (4): Base, Campus, _InstitutionalCatalog, Shift

### Community 48 - "health.py"
Cohesion: 0.20
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 51 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 366 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `LoginPage.tsx` to `Settings`, `routes/roles.py`, `.switch_institution`, `database.py`, `main.py`, `MemberDialog.tsx`, `HomePage.tsx`, `sqlalchemy`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_auth_postgres_integration.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0907258064516129 - nodes in this community are weakly interconnected._
- **Why does `AuthService` connect `LoginPage.tsx` to `routes/auth.py`, `Settings`, `routes/roles.py`, `auth_service.py`, `.switch_institution`, `LoginRateLimiter`, `auth_repository.py`, `MemberDialog.tsx`, `HomePage.tsx`, `sqlalchemy`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `AuthService` (e.g. with `get_csrf()` and `get_me()`) actually correct?**
  _`AuthService` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `Settings` be split into smaller, more focused modules?**
  _Cohesion score 0.1265597147950089 - nodes in this community are weakly interconnected._