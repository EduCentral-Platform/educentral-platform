# Graph Report - app  (2026-12-25)

## Corpus Check
- 156 files · ~62,550 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 12, .woff 2, .example 1)

## Summary
- 1287 nodes · 3143 edges · 76 communities (54 shown, 22 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `719d9eb1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AuthService
- seed.py
- test_edu19_database_guards
- test_auth_api.py
- with
- errors.py
- RoleService
- api
- react-router
- security.py
- EduCentral · Plataforma
- main.py
- organization.types.ts
- UsersPage.tsx
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- RolesPage.tsx
- eslint.config.js
- react-router
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- users.types.ts
- .prettierrc.json
- AssignmentsPage.tsx
- Backend de EduCentral
- RolesPage.tsx
- EDU-16-role-management.md
- routes/roles.py
- Frontend de EduCentral
- routes/students.py
- vite-env.d.ts
- educentral-api
- AuthService
- models/__init__.py
- vite.config.ts
- pytest
- GradesPage.tsx
- roster
- test_students.py
- database.py
- sqlalchemy
- main.py
- deps.py
- uuid
- set_tenant_context
- isApiError
- 3. Fases de Implementación
- @tanstack/react-query
- devDependencies
- AGENTS.md
- isApiError
- provision_team.py
- zod
- Settings
- schemas/auth.py
- OrganizationPage.tsx
- LogoForm.tsx
- organizationActions
- LoginForm.test.tsx
- Props
- Props
- Props
- Props
- InstitutionForm.tsx
- DialogProps
- Props

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 65 edges
2. `Settings` - 33 edges
3. `AuthService` - 33 edges
4. `AppError` - 33 edges
5. `react` - 31 edges
6. `@tanstack/react-query` - 31 edges
7. `set_tenant_context()` - 27 edges
8. `react-router` - 25 edges
9. `Base` - 24 edges
10. `StudentRepository` - 22 edges

## Surprising Connections (you probably didn't know these)
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py

## Import Cycles
- None detected.

## Communities (76 total, 22 thin omitted)

### Community 0 - "AuthService"
Cohesion: 0.22
Nodes (8): _clear_cookie(), get_csrf(), get_me(), login(), logout(), _set_cookie(), switch_institution(), AuthService

### Community 1 - "seed.py"
Cohesion: 0.11
Nodes (15): hash_password(), provision(), main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), Institution (+7 more)

### Community 2 - "test_edu19_database_guards"
Cohesion: 0.15
Nodes (4): test_admin_manages_custom_roles_in_active_institution(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres(), database_ok(), test_health_returns_503_when_database_is_down()

### Community 3 - "test_auth_api.py"
Cohesion: 0.13
Nodes (14): InstitutionSummary, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository (+6 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.10
Nodes (7): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error(), generate_request_id()

### Community 6 - "RoleService"
Cohesion: 0.15
Nodes (6): AppError, SessionProfile, RoleRepository, forbidden(), RoleService, service()

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "react-router"
Cohesion: 0.39
Nodes (5): App(), NotFoundPage(), router, routes, react-router

### Community 9 - "security.py"
Cohesion: 0.09
Nodes (16): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), needs_password_rehash(), verify_dummy_password() (+8 more)

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 12 - "organization.types.ts"
Cohesion: 0.11
Nodes (28): institution, session, token, apiTimePattern, campusesSchema, campusFormSchema, CampusFormValues, CampusInput (+20 more)

### Community 13 - "UsersPage.tsx"
Cohesion: 0.20
Nodes (14): Layout(), NavItem, navItems, useAssignmentsSession(), LogoutButton(), logout(), listMembers(), readSession() (+6 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.11
Nodes (37): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+29 more)

### Community 16 - "package.json"
Cohesion: 0.18
Nodes (10): jsdom@^29.1.1, tailwindcss@^4.3.5, engines, node, name, private, type, version (+2 more)

### Community 17 - "RolesPage.tsx"
Cohesion: 0.12
Nodes (10): EffectiveGrant, extract_unique_permission_codes(), is_account_active(), is_session_live(), IssuedPreauthCsrf, select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active() (+2 more)

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "react-router"
Cohesion: 0.14
Nodes (16): getHealth(), Health, Access, HomePage(), Icon(), iconGraphics, IconName, LogoMark() (+8 more)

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
Cohesion: 0.11
Nodes (25): listRoles(), rolesQuery(), MemberDialog(), run(), RegistrationForm(), registrationSchema, RolesForm(), errorText() (+17 more)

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
Nodes (27): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+19 more)

### Community 30 - "routes/roles.py"
Cohesion: 0.22
Nodes (9): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+1 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.29
Nodes (6): Comandos, Configuración institucional · EDU-15 / HU-002, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "routes/students.py"
Cohesion: 0.09
Nodes (20): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster_detail() (+12 more)

### Community 41 - "AuthService"
Cohesion: 0.09
Nodes (3): IssuedSession, AuthRepository, _auth_required_error()

### Community 42 - "models/__init__.py"
Cohesion: 0.17
Nodes (13): Base, AuthSession, AdminGuard, MembershipEvent, Campus, _InstitutionalCatalog, Shift, Enrollment (+5 more)

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "pytest"
Cohesion: 0.15
Nodes (13): Team, catalog(), test_shared_mailbox_rejected(), test_team_provisioning(), campus(), catalogs(), reject(), test_catalogs_and_brand() (+5 more)

### Community 45 - "GradesPage.tsx"
Cohesion: 0.14
Nodes (19): csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile, token (+11 more)

### Community 46 - "roster"
Cohesion: 0.09
Nodes (41): vitest@^4.1.12, enrollment, group, id, issue(), Result, revision, term (+33 more)

### Community 47 - "test_students.py"
Cohesion: 0.21
Nodes (8): add_group(), db(), test_edu19_database_guards(), execute(), reject(), test_student_lifecycle(), session(), intercept()

### Community 48 - "database.py"
Cohesion: 0.15
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 49 - "sqlalchemy"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 51 - "deps.py"
Cohesion: 0.11
Nodes (8): get_app_settings(), get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), get_role_service(), roster(), get_db_session()

### Community 52 - "uuid"
Cohesion: 0.12
Nodes (7): password(), test_personal_audit_scope_and_revocation(), intercept(), call(), check_panel(), login(), run()

### Community 53 - "set_tenant_context"
Cohesion: 0.16
Nodes (9): set_tenant_context(), seed_organization(), add_user(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin() (+1 more)

### Community 54 - "isApiError"
Cohesion: 0.30
Nodes (11): Expired(), getInstitution(), listCampuses(), listShifts(), organizationKeys(), requiresLogin(), InstitutionSummary, Notice() (+3 more)

### Community 55 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 56 - "@tanstack/react-query"
Cohesion: 0.47
Nodes (3): NON_RETRYABLE_STATUSES, queryClient, @tanstack/react-query

### Community 57 - "devDependencies"
Cohesion: 0.15
Nodes (13): devDependencies, eslint@^10.17.0, prettier@^3.10.3, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3, eslint (+5 more)

### Community 60 - "isApiError"
Cohesion: 0.35
Nodes (12): CampusDialog(), submit(), CampusesSection(), changeStatus(), ConfirmDialog(), organizationErrorText(), ShiftDialog(), submit() (+4 more)

### Community 61 - "provision_team.py"
Cohesion: 0.18
Nodes (4): mailbox(), main(), MemberInput, NewInstitution

### Community 62 - "zod"
Cohesion: 0.18
Nodes (11): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+3 more)

### Community 64 - "schemas/auth.py"
Cohesion: 0.17
Nodes (8): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MeResponse, MyInstitutionResponse, SwitchInstitutionRequest, Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

### Community 65 - "OrganizationPage.tsx"
Cohesion: 0.13
Nodes (13): Campus, Shift, BackendOptions, baseInstitution, Call, Intercept, makeBackend(), managerSession (+5 more)

### Community 66 - "LogoForm.tsx"
Cohesion: 0.19
Nodes (10): formatBytes(), LogoForm(), submit(), Props, institutionLogoUrl(), logoErrorText(), logoFormSchema, LogoFormValues (+2 more)

### Community 68 - "LoginForm.test.tsx"
Cohesion: 0.40
Nodes (4): @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, @testing-library/react, @testing-library/user-event

### Community 73 - "InstitutionForm.tsx"
Cohesion: 0.19
Nodes (10): COMMON_TIMEZONES, InstitutionForm(), submit(), Props, Institution, institutionFormSchema, InstitutionFormValues, institutionFormValues() (+2 more)

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 477 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppError` connect `RoleService` to `AuthService`, `errors.py`, `security.py`, `routes/roles.py`, `routes/students.py`, `AuthService`, `pytest`, `deps.py`, `3. Fases de Implementación`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `seed.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11095305832147938 - nodes in this community are weakly interconnected._
- **Why does `isApiError()` connect `isApiError` to `organization.types.ts`, `UsersPage.tsx`, `AttendanceReviewPage.tsx`, `users.types.ts`, `AssignmentsPage.tsx`, `RolesPage.tsx`, `GradesPage.tsx`, `roster`, `isApiError`, `@tanstack/react-query`, `LogoForm.tsx`, `InstitutionForm.tsx`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `AuthService` (e.g. with `get_csrf()` and `get_me()`) actually correct?**
  _`AuthService` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_auth_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13257575757575757 - nodes in this community are weakly interconnected._