---
title: "Modelo de datos EDU-10"
sidebar_label: "Modelo de datos (EDU-10)"
description: "ER PostgreSQL 3FN, diccionario, claves, restricciones, índices, contratos API y diseño analítico futuro de EDU-10 / HT-005."
---

EDU-10 / HT-005 define el contrato técnico del MVP de EduCentral. Estado: **Propuesta — pendiente de aprobación**. Artefactos: [DDL PostgreSQL](/edu10/modelo-oltp.sql) y [OpenAPI](/edu10/openapi.yaml).

## Diagrama ER

```mermaid
erDiagram
    institutions ||--o{ memberships : delimita
    users ||--o{ memberships : user_id
    institutions ||--o{ roles : delimita
    institutions ||--o{ role_permissions : delimita
    roles ||--o{ role_permissions : role_id
    permissions ||--o{ role_permissions : permission_id
    institutions ||--o{ membership_roles : delimita
    memberships ||--o{ membership_roles : membership_id
    roles ||--o{ membership_roles : role_id
    institutions ||--o{ sessions_auth : delimita
    memberships ||--o{ sessions_auth : membership_id
    institutions ||--o{ campuses : delimita
    institutions ||--o{ shifts : delimita
    campuses ||--o{ shifts : campus_id
    institutions ||--o{ academic_years : delimita
    institutions ||--o{ academic_periods : delimita
    academic_years ||--o{ academic_periods : academic_year_id
    institutions ||--o{ grade_levels : delimita
    institutions ||--o{ groups : delimita
    shifts ||--o{ groups : shift_id
    grade_levels ||--o{ groups : grade_level_id
    academic_years ||--o{ groups : academic_year_id
    institutions ||--o{ subjects : delimita
    institutions ||--o{ students : delimita
    institutions ||--o{ enrollments : delimita
    students ||--o{ enrollments : student_id
    groups ||--o{ enrollments : group_id
    institutions ||--o{ teaching_assignments : delimita
    memberships ||--o{ teaching_assignments : teacher_membership_id
    groups ||--o{ teaching_assignments : group_id
    subjects ||--o{ teaching_assignments : subject_id
    institutions ||--o{ group_directors : delimita
    groups ||--o{ group_directors : group_id
    memberships ||--o{ group_directors : membership_id
    institutions ||--o{ class_sessions : delimita
    teaching_assignments ||--o{ class_sessions : assignment_id
    institutions ||--o{ attendance_records : delimita
    class_sessions ||--o{ attendance_records : session_id
    enrollments ||--o{ attendance_records : enrollment_id
    memberships o|--o{ attendance_records : confirmed_by
    institutions ||--o{ grade_scales : delimita
    institutions ||--o{ grading_schemes : delimita
    academic_periods ||--o{ grading_schemes : period_id
    teaching_assignments ||--o{ grading_schemes : assignment_id
    grade_scales ||--o{ grading_schemes : scale_id
    institutions ||--o{ grading_components : delimita
    grading_schemes ||--o{ grading_components : scheme_id
    institutions ||--o{ grade_records : delimita
    grading_components ||--o{ grade_records : component_id
    enrollments ||--o{ grade_records : enrollment_id
    memberships ||--o{ grade_records : updated_by
    institutions ||--o{ period_revisions : delimita
    academic_periods ||--o{ period_revisions : period_id
    memberships ||--o{ period_revisions : closed_by
    institutions ||--o{ bulletin_snapshots : delimita
    period_revisions ||--o{ bulletin_snapshots : revision_id
    students ||--o{ bulletin_snapshots : student_id
    institutions ||--o{ report_cards : delimita
    bulletin_snapshots ||--o{ report_cards : snapshot_id
    institutions ||--o{ audit_log : delimita
    memberships o|--o{ audit_log : actor_membership_id
    institutions ||--o{ import_jobs : delimita
    memberships ||--o{ import_jobs : actor_id
    institutions ||--o{ idempotency_keys : delimita
    memberships ||--o{ idempotency_keys : actor_id
    institutions {
        uuid id PK
    }
    users {
        uuid id PK
    }
    permissions {
        uuid id PK
    }
    memberships {
        uuid id PK
        uuid institution_id FK
        uuid user_id FK
    }
    roles {
        uuid id PK
        uuid institution_id FK
    }
    role_permissions {
        uuid id PK
        uuid institution_id FK
        uuid role_id FK
        uuid permission_id FK
    }
    membership_roles {
        uuid id PK
        uuid institution_id FK
        uuid membership_id FK
        uuid role_id FK
    }
    sessions_auth {
        uuid id PK
        uuid institution_id FK
        uuid membership_id FK
    }
    campuses {
        uuid id PK
        uuid institution_id FK
    }
    shifts {
        uuid id PK
        uuid institution_id FK
        uuid campus_id FK
    }
    academic_years {
        uuid id PK
        uuid institution_id FK
    }
    academic_periods {
        uuid id PK
        uuid institution_id FK
        uuid academic_year_id FK
    }
    grade_levels {
        uuid id PK
        uuid institution_id FK
    }
    groups {
        uuid id PK
        uuid institution_id FK
        uuid shift_id FK
        uuid grade_level_id FK
        uuid academic_year_id FK
    }
    subjects {
        uuid id PK
        uuid institution_id FK
    }
    students {
        uuid id PK
        uuid institution_id FK
    }
    enrollments {
        uuid id PK
        uuid institution_id FK
        uuid student_id FK
        uuid group_id FK
    }
    teaching_assignments {
        uuid id PK
        uuid institution_id FK
        uuid teacher_membership_id FK
        uuid group_id FK
        uuid subject_id FK
    }
    group_directors {
        uuid id PK
        uuid institution_id FK
        uuid group_id FK
        uuid membership_id FK
    }
    class_sessions {
        uuid id PK
        uuid institution_id FK
        uuid assignment_id FK
    }
    attendance_records {
        uuid id PK
        uuid institution_id FK
        uuid session_id FK
        uuid enrollment_id FK
        uuid confirmed_by FK
    }
    grade_scales {
        uuid id PK
        uuid institution_id FK
    }
    grading_schemes {
        uuid id PK
        uuid institution_id FK
        uuid period_id FK
        uuid assignment_id FK
        uuid scale_id FK
    }
    grading_components {
        uuid id PK
        uuid institution_id FK
        uuid scheme_id FK
    }
    grade_records {
        uuid id PK
        uuid institution_id FK
        uuid component_id FK
        uuid enrollment_id FK
        uuid updated_by FK
    }
    period_revisions {
        uuid id PK
        uuid institution_id FK
        uuid period_id FK
        uuid closed_by FK
    }
    bulletin_snapshots {
        uuid id PK
        uuid institution_id FK
        uuid revision_id FK
        uuid student_id FK
    }
    report_cards {
        uuid id PK
        uuid institution_id FK
        uuid snapshot_id FK
    }
    audit_log {
        uuid id PK
        uuid institution_id FK
        uuid actor_membership_id FK
    }
    import_jobs {
        uuid id PK
        uuid institution_id FK
        uuid actor_id FK
    }
    idempotency_keys {
        uuid id PK
        uuid institution_id FK
        uuid actor_id FK
    }
```

## Diccionario por entidad

Todas las PK son UUID; las FK institucionales incluyen `institution_id`. Las tablas puente usan PK técnica y unicidad de negocio. La redundancia de tenant es deliberada para seguridad; los snapshots son excepciones históricas.

| Entidad | PK | FK principales | UNIQUE | Índices | Sensibilidad |
|---|---|---|---|---|---|
| `institutions` | `id` | — | `slug` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `users` | `id` | — | `email` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `permissions` | `id` | — | `code` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `memberships` | `id` | `user_id` → `users` | `user_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `roles` | `id` | — | `name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `role_permissions` | `id` | `role_id` → `roles`, `permission_id` → `permissions` | `role_id, permission_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `membership_roles` | `id` | `membership_id` → `memberships`, `role_id` → `roles` | `membership_id, role_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `sessions_auth` | `id` | `membership_id` → `memberships` | `id_hash` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `campuses` | `id` | — | `name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `shifts` | `id` | `campus_id` → `campuses` | `campus_id, name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `academic_years` | `id` | — | `year` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `academic_periods` | `id` | `academic_year_id` → `academic_years` | `academic_year_id, name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `grade_levels` | `id` | — | `name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `groups` | `id` | `shift_id` → `shifts`, `grade_level_id` → `grade_levels`, `academic_year_id` → `academic_years` | `shift_id, academic_year_id, name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `subjects` | `id` | — | `code` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `students` | `id` | — | `external_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `enrollments` | `id` | `student_id` → `students`, `group_id` → `groups` | `student_id, group_id, start_date` | `group_id, status`; `group_id` | Restringida |
| `teaching_assignments` | `id` | `teacher_membership_id` → `memberships`, `group_id` → `groups`, `subject_id` → `subjects` | `teacher_membership_id, group_id, subject_id, start_date` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `group_directors` | `id` | `group_id` → `groups`, `membership_id` → `memberships` | `group_id, membership_id, start_date` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `class_sessions` | `id` | `assignment_id` → `teaching_assignments` | `assignment_id, session_date, block` | `session_date, status` | Institucional |
| `attendance_records` | `id` | `session_id` → `class_sessions`, `enrollment_id` → `enrollments`, `confirmed_by` → `memberships` | `session_id, enrollment_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `grade_scales` | `id` | — | `name` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `grading_schemes` | `id` | `period_id` → `academic_periods`, `assignment_id` → `teaching_assignments`, `scale_id` → `grade_scales` | `period_id, assignment_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `grading_components` | `id` | `scheme_id` → `grading_schemes` | `scheme_id, name`; `scheme_id, position` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `grade_records` | `id` | `component_id` → `grading_components`, `enrollment_id` → `enrollments`, `updated_by` → `memberships` | `component_id, enrollment_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `period_revisions` | `id` | `period_id` → `academic_periods`, `closed_by` → `memberships` | `period_id, version` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `bulletin_snapshots` | `id` | `revision_id` → `period_revisions`, `student_id` → `students` | `revision_id, student_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `report_cards` | `id` | `snapshot_id` → `bulletin_snapshots` | `snapshot_id` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |
| `audit_log` | `id` | `actor_membership_id` → `memberships` | — | `created_at`; `actor_membership_id` | Restringida |
| `import_jobs` | `id` | `actor_id` → `memberships` | `checksum` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Institucional |
| `idempotency_keys` | `id` | `actor_id` → `memberships` | `actor_id, operation, key` | `permission_id`; `role_id`; `membership_id`; `grade_level_id`; `academic_year_id`; `group_id`; `subject_id`; `membership_id`; `enrollment_id`; `confirmed_by`; `assignment_id`; `scale_id`; `enrollment_id`; `updated_by`; `closed_by`; `student_id`; `actor_id` | Restringida |

## Restricciones y reglas de aplicación

| Regla | Base de datos | Servicio / dominio |
|---|---|---|
| Aislamiento | FK compuestas, RLS forzada | Derivar tenant de sesión; verificar membresía y alcance. |
| Matrícula/asignación | Vigencia y exclusión de matrícula solapada | Validar año, grupo y rol docente; bloquear asignaciones incompatibles. |
| Periodo/sesión | Fecha válida y bloque único | Comprobar vigencia, periodo abierto y cancelación. |
| Asistencia | UNIQUE sesión/matrícula | Confirmar todos los elegibles; no confundir pendiente con ausente. |
| Notas | UNIQUE componente/matrícula, NUMERIC | Validar escala y suma de pesos 100%; NULL no equivale a cero. |
| Cierre | Revisión única | Bloquear periodo, validar faltantes, congelar snapshot. |
| Auditoría | Trigger append-only | Motivo, actor, resultado y request_id; sin secretos. |

La sesión de base de datos debe usar un rol sin BYPASSRLS ni privilegios de propietario; configurar `app.institution_id` con `set_config` local a la transacción tras autenticar. El acceso inicial a identidad y membresías requiere un mecanismo de bootstrap restringido, separado del rol de consultas institucionales. No otorgar acceso directo a hashes ni credenciales.

## Contratos API

REST JSON `/api/v1`; `/health` fuera del prefijo. [Contrato descargable](/edu10/openapi.yaml).

- Errores: `code`, `message`, `details`, `request_id`.
- Paginación offset: 50 por defecto, máximo 100; orden estable.
- Cookie `__Host-educentral`, Secure, HttpOnly, SameSite, Path=/, sin Domain; CSRF en escrituras.
- Permisos por operación y alcance de recurso; los códigos propuestos requieren revisión RBAC.
- 401 sin sesión, 403 sin permiso, 404 no visible, 409 conflicto, 422 validación, 429 límite, 500 error interno.

## Arquitectura y transacciones

Routers FastAPI/Pydantic → servicios → dominio → repositorios SQLAlchemy → PostgreSQL. Alembic se implementa en Sprint 2. El dominio no depende de HTTP ni ORM.

Unidad de trabajo por operación; READ COMMITTED y bloqueo en orden periodo → sesión/esquema → registros. Guardar y confirmar lotes de forma atómica; cierre y edición comparten bloqueo de periodo. Idempotencia por actor, operación y clave con hash de petición; mismo hash devuelve resultado anterior, otro hash genera 409. Auditoría exitosa en la transacción; fallos en registro independiente.

## Indicadores del MVP

| Indicador | Fórmula |
|---|---|
| Asistencia estudiantil | (presentes + tardanzas) / registros confirmados elegibles |
| Cumplimiento del registro | sesiones vencidas confirmadas / sesiones esperadas vencidas no canceladas |

Denominador cero: N/D. Ejemplo sintético: 8 de 10 sesiones = 80 %.

## Archivo analítico futuro

Snowflake (HT-009 / EDU-41) queda fuera del MVP. PostgreSQL es fuente de verdad; extracción incremental con watermark y desempate por ID, staging protegido, validación y modelo dimensional. Hechos de asistencia, notas y sesiones; dimensiones de institución, sede, materia, periodo y fecha. Desidentificar estudiantes y docentes, conciliar conteos, controlar acceso y retención. El MVP utiliza agregaciones SQL.

## Decisiones pendientes

Todos los puntos siguientes son **Propuesta — pendiente de aprobación del PO**:

1. RLS: el DDL incorpora políticas por tenant y FORCE RLS, conforme a la instrucción del equipo; ratificar en ADR-002 y validar bootstrap.
2. Escala exclusivamente numérica en MVP; ratificar exclusión de letras.
3. Reponderación de componentes opcionales faltantes: propuesta de normalizar pesos disponibles; ratificar.
4. Boletín consolidado por estudiante y revisión en traslados: ratificar.
5. Determinar si asistencia pendiente bloquea el cierre; no asumir una política definitiva.
6. PDF en `bytea` de máximo 5 MiB: ratificar impacto en respaldo y tamaño.
7. Enmienda de nombres `period_revisions`, `bulletin_snapshots`, `grading_schemes` y demás ajustes del modelo; actualizar diccionario aprobado en PR separado.
8. UUID v4 y mecanismo de identidad inicial; ratificar antes de implementación.

Referencias: [ADR-001](/docs/arranque/adr-001-arquitectura/), [ADR-002](/docs/arranque/adr-002-base-datos/) y [diccionario vigente](/docs/arranque/diccionario-datos/).
