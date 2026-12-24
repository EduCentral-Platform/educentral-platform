# Graph Report - educentral-platform  (2026-12-24)

## Corpus Check
- 132 files · ~48,483 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 1130 nodes · 2637 edges · 61 communities (42 shown, 19 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 173 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c7e10971`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- RolesPage.tsx
- models/__init__.py
- pytest
- test_auth_api.py
- with
- middleware.py
- AppError
- api
- react-router
- security.py
- EduCentral · Plataforma
- LoginRateLimiter
- AuthService
- EffectiveGrant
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
- 3. Fases de Implementación
- Backend de EduCentral
- Settings
- EDU-16-role-management.md
- main.py
- Frontend de EduCentral
- vite-env.d.ts
- educentral-api
- routes/students.py
- set_tenant_context
- vite.config.ts
- AssignmentsPage.tsx
- LoginForm.tsx
- provision_team.py
- AcademicPage.tsx
- health.py
- sqlalchemy
- isApiError
- @tanstack/react-query
- uuid
- .effective_session_secret
- HomePage.tsx
- test_health.py
- devDependencies
- test_auth_postgres_integration.py
- @types/node@^22.0.0
- typescript@~5.9.3

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 36 edges
2. `Settings` - 32 edges
3. `AppError` - 32 edges
4. `AuthService` - 27 edges
5. `set_tenant_context()` - 27 edges
6. `Base` - 24 edges
7. `StudentRepository` - 22 edges
8. `RoleService` - 22 edges
9. `_InMemoryAuthRepository` - 21 edges
10. `react-router` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Institution`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (61 total, 19 thin omitted)

### Community 0 - "RolesPage.tsx"
Cohesion: 0.10
Nodes (29): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+21 more)

### Community 1 - "models/__init__.py"
Cohesion: 0.17
Nodes (12): Base, AdminGuard, MembershipEvent, Campus, _InstitutionalCatalog, Shift, Enrollment, EnrollmentFields (+4 more)

### Community 2 - "pytest"
Cohesion: 0.13
Nodes (12): seed_organization(), test_shared_mailbox_rejected(), campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity() (+4 more)

### Community 3 - "test_auth_api.py"
Cohesion: 0.13
Nodes (14): InstitutionSummary, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository (+6 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 6 - "AppError"
Cohesion: 0.08
Nodes (19): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+11 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "react-router"
Cohesion: 0.14
Nodes (16): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, zod@^4.6.7, App() (+8 more)

### Community 9 - "security.py"
Cohesion: 0.14
Nodes (8): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_opaque_token_and_sha256_digest()

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (20): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+12 more)

### Community 12 - "AuthService"
Cohesion: 0.14
Nodes (3): AuthSession, AuthRepository, AuthService

### Community 13 - "EffectiveGrant"
Cohesion: 0.22
Nodes (3): EffectiveGrant, extract_unique_permission_codes(), test_extract_unique_permission_codes_is_sorted_and_deduplicated()

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.08
Nodes (51): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+43 more)

### Community 16 - "package.json"
Cohesion: 0.15
Nodes (12): recharts@^3.11.3, jsdom@^29.1.1, prettier@^3.10.3, engines, node, name, private, type (+4 more)

### Community 17 - "auth_repository.py"
Cohesion: 0.18
Nodes (6): is_account_active(), is_session_live(), select_initial_institution_id(), test_is_account_active(), test_is_session_live(), test_select_initial_institution_id()

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "auth_service.py"
Cohesion: 0.11
Nodes (10): needs_password_rehash(), verify_dummy_password(), verify_password(), IssuedPreauthCsrf, IssuedSession, _auth_invalid_error(), _auth_required_error(), _utc_now() (+2 more)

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
Nodes (20): DialogProps, registrationSchema, getMember(), membershipActions(), account, member, session, token (+12 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "Settings"
Cohesion: 0.06
Nodes (24): get_app_settings(), get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me() (+16 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.40
Nodes (4): Comandos, Frontend de EduCentral, Inicio de sesión, Roles y permisos · EDU-16 / EDU-50

### Community 41 - "routes/students.py"
Cohesion: 0.08
Nodes (21): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster() (+13 more)

### Community 42 - "set_tenant_context"
Cohesion: 0.24
Nodes (8): set_tenant_context(), add_user(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin(), test_replacement_and_history()

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (36): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+28 more)

### Community 45 - "LoginForm.tsx"
Cohesion: 0.12
Nodes (20): vitest@^4.1.12, csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile (+12 more)

### Community 46 - "provision_team.py"
Cohesion: 0.08
Nodes (21): hash_password(), mailbox(), main(), MemberInput, NewInstitution, provision(), Team, main() (+13 more)

### Community 47 - "AcademicPage.tsx"
Cohesion: 0.13
Nodes (26): list(), message(), options(), save(), base, Catalog, date, formSchema() (+18 more)

### Community 48 - "health.py"
Cohesion: 0.18
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 49 - "sqlalchemy"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 50 - "isApiError"
Cohesion: 0.25
Nodes (12): LogoutButton(), logout(), MemberDialog(), run(), RegistrationForm(), RolesForm(), errorText(), listMembers() (+4 more)

### Community 51 - "@tanstack/react-query"
Cohesion: 0.26
Nodes (9): @tanstack/react-query@^5.108.7, Layout(), NavItem, navItems, useAssignmentsSession(), readSession(), accessFor(), useUsersSession() (+1 more)

### Community 52 - "uuid"
Cohesion: 0.14
Nodes (6): password(), intercept(), call(), check_panel(), login(), run()

### Community 54 - "HomePage.tsx"
Cohesion: 0.25
Nodes (8): getHealth(), Health, HomePage(), stack, useHealthQuery(), api, formatPercent(), percentFormatter

### Community 57 - "devDependencies"
Cohesion: 0.15
Nodes (13): devDependencies, eslint@^10.17.0, tailwindcss@^4.3.5, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, @types/react@^19.2.0, @types/react-dom@^19.2.0, eslint (+5 more)

### Community 58 - "test_auth_postgres_integration.py"
Cohesion: 0.12
Nodes (12): test_admin_manages_custom_roles_in_active_institution(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres(), catalog(), add_group(), db(), test_edu19_database_guards(), execute(), reject() (+4 more)

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 419 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppError` connect `AppError` to `pytest`, `routes/students.py`, `AuthService`, `auth_service.py`, `.effective_session_secret`, `3. Fases de Implementación`, `Settings`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 18 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `RolesPage.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.10384068278805121 - nodes in this community are weakly interconnected._
- **Why does `Settings` connect `Settings` to `test_auth_api.py`, `AppError`, `auth_service.py`, `.effective_session_secret`, `test_auth_postgres_integration.py`, `main.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `AppError` (e.g. with `StudentRepository` and `RoleService`) actually correct?**
  _`AppError` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.13438735177865613 - nodes in this community are weakly interconnected._