# Graph Report - educentral-platform  (2026-12-24)

## Corpus Check
- 131 files · ~49,259 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 1117 nodes · 2585 edges · 64 communities (43 shown, 21 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 171 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1b7aefd0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- role_service.py
- test_students.py
- test_auth_api.py
- with
- errors.py
- routes/roles.py
- api
- react-router
- security.py
- EduCentral · Plataforma
- LoginRateLimiter
- auth_service.py
- apiClient.ts
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- get_role_service
- eslint.config.js
- HomePage.tsx
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- users.types.ts
- .prettierrc.json
- AssignmentsPage.tsx
- Backend de EduCentral
- RolesPage.tsx
- EDU-16-role-management.md
- isApiError
- Frontend de EduCentral
- routes/students.py
- vite-env.d.ts
- educentral-api
- auth_service.py
- models/__init__.py
- vite.config.ts
- pytest
- LoginForm.tsx
- seed.py
- main.py
- health.py
- sqlalchemy
- middleware.py
- 3. Fases de Implementación
- tenant_isolation.py
- set_tenant_context
- @types/node@^22.0.0
- test_auth_postgres_integration.py
- devDependencies
- AGENTS.md
- typescript@~5.9.3
- provision_team.py
- dependencies

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 34 edges
2. `Settings` - 33 edges
3. `AppError` - 33 edges
4. `AuthService` - 33 edges
5. `set_tenant_context()` - 27 edges
6. `Base` - 24 edges
7. `StudentRepository` - 22 edges
8. `RoleService` - 22 edges
9. `_InMemoryAuthRepository` - 21 edges
10. `react-router` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Institution`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (64 total, 21 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.08
Nodes (20): get_app_settings(), get_auth_service(), get_client_ip(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me(), login() (+12 more)

### Community 1 - "role_service.py"
Cohesion: 0.17
Nodes (7): Membership, MembershipRole, Permission, Role, RolePermission, RoleRepository, Fase 2 — Base de datos, migración Alembic y seed sintético

### Community 2 - "test_students.py"
Cohesion: 0.21
Nodes (8): add_group(), db(), test_edu19_database_guards(), execute(), reject(), test_student_lifecycle(), session(), intercept()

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
Nodes (11): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+3 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "react-router"
Cohesion: 0.16
Nodes (12): App(), Layout(), NavItem, navItems, NotFoundPage(), readSession(), useUsersSession(), NON_RETRYABLE_STATUSES (+4 more)

### Community 9 - "security.py"
Cohesion: 0.08
Nodes (14): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), needs_password_rehash(), verify_dummy_password() (+6 more)

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 12 - "auth_service.py"
Cohesion: 0.11
Nodes (12): EffectiveGrant, extract_unique_permission_codes(), is_account_active(), is_session_live(), IssuedSession, select_initial_institution_id(), SessionProfile, _auth_required_error() (+4 more)

### Community 13 - "apiClient.ts"
Cohesion: 0.18
Nodes (14): getHealth(), Health, useHealthQuery(), ApiErrorPayload, ApiRequestOptions, HttpMethod, QueryParamValue, api (+6 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.11
Nodes (37): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+29 more)

### Community 16 - "package.json"
Cohesion: 0.15
Nodes (12): recharts@^3.11.3, eslint@^10.17.0, prettier@^3.10.3, engines, node, name, private, type (+4 more)

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "HomePage.tsx"
Cohesion: 0.13
Nodes (18): vitest@^4.1.12, Access, HomePage(), Icon(), iconGraphics, IconName, LogoMark(), modules (+10 more)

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
Cohesion: 0.09
Nodes (23): listRoles(), DialogProps, RegistrationForm(), registrationSchema, RolesForm(), getMember(), membershipActions(), account (+15 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.08
Nodes (38): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+30 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "RolesPage.tsx"
Cohesion: 0.11
Nodes (28): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+20 more)

### Community 30 - "isApiError"
Cohesion: 0.36
Nodes (11): LogoutButton(), logout(), MemberDialog(), run(), errorText(), listMembers(), requiresLogin(), Directory() (+3 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.33
Nodes (5): Comandos, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "routes/students.py"
Cohesion: 0.08
Nodes (22): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster() (+14 more)

### Community 41 - "auth_service.py"
Cohesion: 0.08
Nodes (6): IssuedPreauthCsrf, AuthSession, AuthRepository, AuthService, _csrf_invalid_error(), _utc_now()

### Community 42 - "models/__init__.py"
Cohesion: 0.16
Nodes (13): Base, User, AdminGuard, MembershipEvent, Campus, _InstitutionalCatalog, Shift, Enrollment (+5 more)

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "pytest"
Cohesion: 0.14
Nodes (12): catalog(), test_shared_mailbox_rejected(), campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity() (+4 more)

### Community 45 - "LoginForm.tsx"
Cohesion: 0.15
Nodes (19): csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile, token (+11 more)

### Community 46 - "seed.py"
Cohesion: 0.12
Nodes (9): main(), seed_organization(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), Institution, test_admin_manages_custom_roles_in_active_institution() (+1 more)

### Community 48 - "health.py"
Cohesion: 0.20
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 49 - "sqlalchemy"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 51 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 52 - "tenant_isolation.py"
Cohesion: 0.13
Nodes (6): password(), intercept(), call(), check_panel(), login(), run()

### Community 53 - "set_tenant_context"
Cohesion: 0.19
Nodes (9): get_db_session(), set_tenant_context(), add_user(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin() (+1 more)

### Community 57 - "devDependencies"
Cohesion: 0.17
Nodes (12): devDependencies, jsdom@^29.1.1, tailwindcss@^4.3.5, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, @types/react@^19.2.0, @types/react-dom@^19.2.0, jsdom (+4 more)

### Community 61 - "provision_team.py"
Cohesion: 0.15
Nodes (8): hash_password(), mailbox(), main(), MemberInput, NewInstitution, provision(), Team, test_team_provisioning()

### Community 62 - "dependencies"
Cohesion: 0.18
Nodes (11): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, @tanstack/react-query@^5.108.7, zod@^4.6.7 (+3 more)

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 422 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `routes/auth.py` to `test_students.py`, `test_auth_api.py`, `routes/roles.py`, `auth_service.py`, `get_role_service`, `auth_service.py`, `seed.py`, `main.py`, `.effective_cookie_secure`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `routes/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0822746521476104 - nodes in this community are weakly interconnected._
- **Why does `AppError` connect `routes/students.py` to `role_service.py`, `errors.py`, `routes/roles.py`, `security.py`, `auth_service.py`, `get_role_service`, `auth_service.py`, `pytest`, `3. Fases de Implementación`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `AppError` (e.g. with `StudentRepository` and `AuthService`) actually correct?**
  _`AppError` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_auth_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1265597147950089 - nodes in this community are weakly interconnected._