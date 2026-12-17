# Graph Report - educentral-platform  (2026-12-17)

## Corpus Check
- 114 files · ~40,465 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 962 nodes · 2141 edges · 56 communities (37 shown, 19 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 134 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fcb77392`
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
- react-router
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
- MemberDialog.tsx
- .prettierrc.json
- AssignmentsPage.tsx
- Backend de EduCentral
- RolesPage.tsx
- EDU-16 · Gestión de roles
- isApiError
- Frontend de EduCentral
- vite-env.d.ts
- educentral-api
- .switch_institution
- useUsersSession
- vite.config.ts
- test_organization.py
- LoginForm.tsx
- seed.py
- health.py
- sqlalchemy
- main.py
- 3. Fases de Implementación
- uuid
- database.py
- generate_request_id
- devDependencies

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 34 edges
2. `Settings` - 32 edges
3. `AuthService` - 31 edges
4. `AppError` - 23 edges
5. `RoleService` - 22 edges
6. `_InMemoryAuthRepository` - 21 edges
7. `LoginRateLimiter` - 19 edges
8. `react-router` - 19 edges
9. `get_auth_service()` - 18 edges
10. `AuthRepository` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `User`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py

## Import Cycles
- None detected.

## Communities (56 total, 19 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.07
Nodes (22): get_app_settings(), get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me() (+14 more)

### Community 1 - "auth_repository.py"
Cohesion: 0.14
Nodes (11): Base, AuthSession, Institution, Membership, MembershipRole, Permission, RolePermission, Campus (+3 more)

### Community 3 - "Settings"
Cohesion: 0.09
Nodes (16): Settings, InstitutionSummary, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf() (+8 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.18
Nodes (6): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error()

### Community 6 - "routes/roles.py"
Cohesion: 0.10
Nodes (18): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+10 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "react-router"
Cohesion: 0.16
Nodes (13): App(), NotFoundPage(), HomePage(), stack, formatPercent(), percentFormatter, NON_RETRYABLE_STATUSES, queryClient (+5 more)

### Community 9 - "auth_service.py"
Cohesion: 0.14
Nodes (8): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_opaque_token_and_sha256_digest()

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
Cohesion: 0.07
Nodes (50): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+42 more)

### Community 16 - "package.json"
Cohesion: 0.15
Nodes (12): @testing-library/user-event@^14.6.15, @types/react@^19.2.0, @types/react-dom@^19.2.0, engines, node, name, private, type (+4 more)

### Community 17 - "domain/auth.py"
Cohesion: 0.14
Nodes (9): EffectiveGrant, extract_unique_permission_codes(), is_account_active(), is_session_live(), select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active(), test_is_session_live() (+1 more)

### Community 18 - "AttendanceReviewPage.tsx"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "MemberDialog.tsx"
Cohesion: 0.12
Nodes (10): hash_password(), needs_password_rehash(), verify_dummy_password(), verify_password(), IssuedPreauthCsrf, IssuedSession, _auth_invalid_error(), _auth_required_error() (+2 more)

### Community 20 - "react"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 21 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 22 - "modelo-datos-edu10.md"
Cohesion: 0.22
Nodes (8): Archivo analítico futuro, Arquitectura y transacciones, Contratos API, Decisiones pendientes, Diagrama ER, Diccionario por entidad, Indicadores del MVP, Restricciones y reglas de aplicación

### Community 23 - "MemberDialog.tsx"
Cohesion: 0.10
Nodes (21): listRoles(), DialogProps, registrationSchema, getMember(), membershipActions(), account, member, session (+13 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (36): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+28 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "RolesPage.tsx"
Cohesion: 0.11
Nodes (28): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+20 more)

### Community 30 - "isApiError"
Cohesion: 0.25
Nodes (13): LogoutButton(), logout(), MemberDialog(), run(), RegistrationForm(), RolesForm(), errorText(), listMembers() (+5 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.40
Nodes (4): Comandos, Frontend de EduCentral, Inicio de sesión, Roles y permisos · EDU-16 / EDU-50

### Community 41 - ".switch_institution"
Cohesion: 0.16
Nodes (4): SessionProfile, AuthService, _csrf_invalid_error(), _utc_now()

### Community 42 - "useUsersSession"
Cohesion: 0.31
Nodes (7): Layout(), NavItem, navItems, useAssignmentsSession(), readSession(), accessFor(), useUsersSession()

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "test_organization.py"
Cohesion: 0.40
Nodes (6): campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity()

### Community 45 - "LoginForm.tsx"
Cohesion: 0.11
Nodes (22): vitest@^4.1.12, csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile (+14 more)

### Community 46 - "seed.py"
Cohesion: 0.21
Nodes (6): main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), User

### Community 48 - "health.py"
Cohesion: 0.15
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 51 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 53 - "database.py"
Cohesion: 0.18
Nodes (3): set_tenant_context(), seed_organization(), test_admin_manages_custom_roles_in_active_institution()

### Community 57 - "devDependencies"
Cohesion: 0.13
Nodes (15): devDependencies, eslint@^10.17.0, jsdom@^29.1.1, prettier@^3.10.3, tailwindcss@^4.3.5, @testing-library/react@^16.3.3, @types/node@^22.0.0, typescript@~5.9.3 (+7 more)

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 384 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `routes/auth.py`, `routes/roles.py`, `.switch_institution`, `auth_repository.py`, `main.py`, `MemberDialog.tsx`, `database.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `routes/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0706605222734255 - nodes in this community are weakly interconnected._
- **Why does `AuthService` connect `.switch_institution` to `routes/auth.py`, `Settings`, `routes/roles.py`, `auth_service.py`, `LoginRateLimiter`, `auth_repository.py`, `MemberDialog.tsx`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `AuthService` (e.g. with `get_csrf()` and `get_me()`) actually correct?**
  _`AuthService` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `auth_repository.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14112903225806453 - nodes in this community are weakly interconnected._