# Graph Report - educentral-platform  (2026-12-23)

## Corpus Check
- 121 files · ~42,277 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 1056 nodes · 2407 edges · 61 communities (44 shown, 17 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 166 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `378ff613`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/auth.py
- models/__init__.py
- test_organization.py
- test_auth_api.py
- with
- errors.py
- AppError
- api
- react-router
- security.py
- EduCentral · Plataforma
- LoginRateLimiter
- AuthService
- dependencies
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- auth_repository.py
- eslint.config.js
- auth_service.py
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- users.types.ts
- .prettierrc.json
- deps.py
- Backend de EduCentral
- routes/auth.py
- EDU-16-role-management.md
- Settings
- Frontend de EduCentral
- vite-env.d.ts
- educentral-api
- routes/students.py
- database.py
- vite.config.ts
- AssignmentsPage.tsx
- LoginForm.tsx
- seed.py
- AcademicPage.tsx
- health.py
- sqlalchemy
- isApiError
- useUsersSession
- attendance.py
- apiClient.ts
- HomePage.tsx
- test_health.py
- devDependencies
- test_students.py
- test_auth_postgres_integration.py
- RolesPanel

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 35 edges
2. `AuthService` - 33 edges
3. `Settings` - 33 edges
4. `AppError` - 33 edges
5. `StudentRepository` - 22 edges
6. `RoleService` - 22 edges
7. `Base` - 21 edges
8. `_InMemoryAuthRepository` - 21 edges
9. `get_auth_service()` - 20 edges
10. `LoginRateLimiter` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `CsrfTokenResponse`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/schemas/auth.py

## Import Cycles
- None detected.

## Communities (61 total, 17 thin omitted)

### Community 0 - "schemas/auth.py"
Cohesion: 0.16
Nodes (8): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MeResponse, MyInstitutionResponse, SwitchInstitutionRequest, Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

### Community 1 - "models/__init__.py"
Cohesion: 0.13
Nodes (17): Base, Institution, Membership, MembershipRole, Permission, RolePermission, User, Campus (+9 more)

### Community 2 - "test_organization.py"
Cohesion: 0.32
Nodes (7): campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity(), db()

### Community 3 - "test_auth_api.py"
Cohesion: 0.14
Nodes (13): auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository, test_cp01_invalid_credentials_and_inactive_accounts_return_generic_error() (+5 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.07
Nodes (15): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error(), generate_request_id(), RequestIDMiddleware (+7 more)

### Community 6 - "AppError"
Cohesion: 0.09
Nodes (19): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+11 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "react-router"
Cohesion: 0.13
Nodes (16): App(), Layout(), NavItem, navItems, NotFoundPage(), NON_RETRYABLE_STATUSES, queryClient, Grant (+8 more)

### Community 9 - "security.py"
Cohesion: 0.13
Nodes (8): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_opaque_token_and_sha256_digest()

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (20): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+12 more)

### Community 12 - "AuthService"
Cohesion: 0.11
Nodes (3): AuthSession, AuthRepository, AuthService

### Community 13 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+5 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.11
Nodes (38): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+30 more)

### Community 16 - "package.json"
Cohesion: 0.18
Nodes (10): jsdom@^29.1.1, prettier@^3.10.3, engines, node, name, private, type, version (+2 more)

### Community 17 - "auth_repository.py"
Cohesion: 0.11
Nodes (10): EffectiveGrant, extract_unique_permission_codes(), InstitutionSummary, is_account_active(), is_session_live(), select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active() (+2 more)

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "auth_service.py"
Cohesion: 0.10
Nodes (11): needs_password_rehash(), verify_dummy_password(), verify_password(), IssuedPreauthCsrf, IssuedSession, _auth_invalid_error(), _auth_required_error(), _csrf_invalid_error() (+3 more)

### Community 20 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 21 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 22 - "modelo-datos-edu10.md"
Cohesion: 0.22
Nodes (8): Archivo analítico futuro, Arquitectura y transacciones, Contratos API, Decisiones pendientes, Diagrama ER, Diccionario por entidad, Indicadores del MVP, Restricciones y reglas de aplicación

### Community 23 - "users.types.ts"
Cohesion: 0.10
Nodes (24): DialogProps, registrationSchema, getMember(), listRoles(), membershipActions(), account, member, session (+16 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "deps.py"
Cohesion: 0.14
Nodes (5): get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), get_role_service()

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "routes/auth.py"
Cohesion: 0.22
Nodes (8): get_app_settings(), _clear_cookie(), get_csrf(), get_me(), login(), logout(), _set_cookie(), switch_institution()

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.50
Nodes (3): Comandos, Frontend de EduCentral, Inicio de sesión

### Community 41 - "routes/students.py"
Cohesion: 0.08
Nodes (21): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster() (+13 more)

### Community 42 - "database.py"
Cohesion: 0.15
Nodes (4): get_db_session(), set_tenant_context(), seed_organization(), test_admin_manages_custom_roles_in_active_institution()

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (36): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+28 more)

### Community 45 - "LoginForm.tsx"
Cohesion: 0.14
Nodes (18): @testing-library/react@^16.3.3, vitest@^4.1.12, csrfSchema, destination(), login(), loginErrors, loginSchema, credentials (+10 more)

### Community 46 - "seed.py"
Cohesion: 0.21
Nodes (6): hash_password(), main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role()

### Community 47 - "AcademicPage.tsx"
Cohesion: 0.13
Nodes (27): list(), message(), options(), save(), base, Catalog, date, formSchema() (+19 more)

### Community 48 - "health.py"
Cohesion: 0.15
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 49 - "sqlalchemy"
Cohesion: 0.22
Nodes (3): upgrade(), upgrade(), upgrade()

### Community 50 - "isApiError"
Cohesion: 0.23
Nodes (13): LogoutButton(), logout(), MemberDialog(), run(), RegistrationForm(), RolesForm(), errorText(), listMembers() (+5 more)

### Community 51 - "useUsersSession"
Cohesion: 0.23
Nodes (8): useAssignmentsSession(), LoginForm(), submit(), AcademicPanel(), LoginPage(), readSession(), accessFor(), useUsersSession()

### Community 53 - "apiClient.ts"
Cohesion: 0.22
Nodes (11): ApiErrorPayload, ApiRequestOptions, HttpMethod, QueryParamValue, api, API_BASE_URL, ApiError, apiRequest() (+3 more)

### Community 54 - "HomePage.tsx"
Cohesion: 0.28
Nodes (7): getHealth(), Health, HomePage(), stack, useHealthQuery(), formatPercent(), percentFormatter

### Community 57 - "devDependencies"
Cohesion: 0.13
Nodes (15): devDependencies, eslint@^10.17.0, tailwindcss@^4.3.5, @testing-library/user-event@^14.6.15, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3 (+7 more)

### Community 58 - "test_students.py"
Cohesion: 0.36
Nodes (5): add_group(), test_edu19_database_guards(), execute(), reject(), test_student_lifecycle()

### Community 60 - "RolesPanel"
Cohesion: 0.60
Nodes (6): RolesPanel(), mutate(), refresh(), run(), select(), submit()

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 401 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppError` connect `AppError` to `errors.py`, `routes/students.py`, `AuthService`, `auth_service.py`, `deps.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `AuthService` (e.g. with `get_csrf()` and `get_me()`) actually correct?**
  _`AuthService` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `models/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12612612612612611 - nodes in this community are weakly interconnected._
- **Why does `AuthService` connect `AuthService` to `test_auth_api.py`, `AppError`, `routes/students.py`, `security.py`, `LoginRateLimiter`, `auth_service.py`, `deps.py`, `routes/auth.py`, `Settings`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_auth_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13978494623655913 - nodes in this community are weakly interconnected._