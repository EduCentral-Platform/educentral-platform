# Graph Report - educentral-platform  (2026-12-24)

## Corpus Check
- 130 files · ~49,022 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 1116 nodes · 2585 edges · 60 communities (42 shown, 18 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 177 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3b643c23`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Settings
- provision_team.py
- test_organization.py
- test_auth_api.py
- with
- errors.py
- routes/roles.py
- api
- react-router
- security.py
- EduCentral · Plataforma
- LoginRateLimiter
- AuthRepository
- dependencies
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- Settings
- eslint.config.js
- HomePage.tsx
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- users.types.ts
- .prettierrc.json
- AssignmentsPage.tsx
- Backend de EduCentral
- apiClient.ts
- EDU-16-role-management.md
- isApiError
- Frontend de EduCentral
- routes/students.py
- vite-env.d.ts
- educentral-api
- .switch_institution
- models/__init__.py
- vite.config.ts
- pytest
- LoginForm.tsx
- seed.py
- role_service.py
- health.py
- database.py
- main.py
- 3. Fases de Implementación
- uuid
- set_tenant_context
- generate_request_id
- database_ok
- isApiError
- AGENTS.md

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
10. `get_auth_service()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Institution`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Permission`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (60 total, 18 thin omitted)

### Community 0 - "Settings"
Cohesion: 0.10
Nodes (19): get_app_settings(), get_auth_service(), get_client_ip(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me(), login() (+11 more)

### Community 1 - "provision_team.py"
Cohesion: 0.15
Nodes (8): hash_password(), mailbox(), main(), MemberInput, NewInstitution, provision(), Team, test_team_provisioning()

### Community 2 - "test_organization.py"
Cohesion: 0.16
Nodes (7): add_group(), test_edu19_database_guards(), execute(), reject(), test_student_lifecycle(), session(), intercept()

### Community 3 - "test_auth_api.py"
Cohesion: 0.08
Nodes (21): EffectiveGrant, extract_unique_permission_codes(), InstitutionSummary, select_initial_institution_id(), auth_env(), override_service(), _FakeDb, _FakeSession (+13 more)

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

### Community 8 - "react-router"
Cohesion: 0.16
Nodes (14): App(), Layout(), NavItem, navItems, NotFoundPage(), LogoutButton(), logout(), api (+6 more)

### Community 9 - "security.py"
Cohesion: 0.12
Nodes (11): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), generate_opaque_token(), hash_token(), verify_dummy_password(), verify_password(), test_argon2id_hash_and_verify() (+3 more)

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 13 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+5 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.07
Nodes (52): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+44 more)

### Community 16 - "package.json"
Cohesion: 0.18
Nodes (10): jsdom@^29.1.1, prettier@^3.10.3, engines, node, name, private, type, version (+2 more)

### Community 17 - "Settings"
Cohesion: 0.09
Nodes (4): get_db(), get_role_service(), Settings, get_db_session()

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "HomePage.tsx"
Cohesion: 0.12
Nodes (18): @testing-library/react@^16.3.3, vitest@^4.1.12, Access, HomePage(), Icon(), iconGraphics, IconName, LogoMark() (+10 more)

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
Nodes (25): listRoles(), rolesQuery(), DialogProps, MemberDialog(), RegistrationForm(), registrationSchema, RolesForm(), getMember() (+17 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (36): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+28 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "apiClient.ts"
Cohesion: 0.11
Nodes (27): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+19 more)

### Community 30 - "isApiError"
Cohesion: 0.26
Nodes (12): useAssignmentsSession(), run(), errorText(), listMembers(), readSession(), requiresLogin(), accessFor(), Directory() (+4 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.33
Nodes (5): Comandos, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "routes/students.py"
Cohesion: 0.08
Nodes (22): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster() (+14 more)

### Community 41 - ".switch_institution"
Cohesion: 0.09
Nodes (13): derive_session_csrf_token(), needs_password_rehash(), is_account_active(), is_session_live(), IssuedPreauthCsrf, IssuedSession, SessionProfile, AuthSession (+5 more)

### Community 42 - "models/__init__.py"
Cohesion: 0.14
Nodes (16): Base, Membership, MembershipRole, User, AdminGuard, MembershipEvent, Campus, _InstitutionalCatalog (+8 more)

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "pytest"
Cohesion: 0.16
Nodes (11): catalog(), test_shared_mailbox_rejected(), campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity() (+3 more)

### Community 45 - "LoginForm.tsx"
Cohesion: 0.15
Nodes (17): csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile, token (+9 more)

### Community 46 - "seed.py"
Cohesion: 0.15
Nodes (9): main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), Institution, test_admin_manages_custom_roles_in_active_institution(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres() (+1 more)

### Community 47 - "role_service.py"
Cohesion: 0.22
Nodes (4): Permission, Role, RolePermission, RoleRepository

### Community 48 - "health.py"
Cohesion: 0.16
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 49 - "database.py"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 51 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 52 - "uuid"
Cohesion: 0.12
Nodes (7): password(), test_personal_audit_scope_and_revocation(), intercept(), call(), check_panel(), login(), run()

### Community 53 - "set_tenant_context"
Cohesion: 0.14
Nodes (9): set_tenant_context(), seed_organization(), add_user(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin() (+1 more)

### Community 57 - "isApiError"
Cohesion: 0.13
Nodes (15): devDependencies, eslint@^10.17.0, tailwindcss@^4.3.5, @testing-library/user-event@^14.6.15, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3 (+7 more)

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 422 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppError` connect `routes/students.py` to `errors.py`, `routes/roles.py`, `Settings`, `.switch_institution`, `pytest`, `role_service.py`, `3. Fases de Implementación`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Settings` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._
- **Why does `set_tenant_context()` connect `set_tenant_context` to `provision_team.py`, `test_organization.py`, `AuthRepository`, `Settings`, `routes/students.py`, `pytest`, `seed.py`, `role_service.py`, `uuid`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `AppError` (e.g. with `StudentRepository` and `AuthService`) actually correct?**
  _`AppError` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `provision_team.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14619883040935672 - nodes in this community are weakly interconnected._