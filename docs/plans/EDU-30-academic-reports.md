# EDU-30 (HU-016) — Informes Académicos y Exportaciones CSV Autorizadas

Documento técnico de **BACKEND** y contrato OpenAPI para **FRONTEND** (Alfredo).

- **Historia:** HU-016 (`EDU-30` en Jira)
- **Rama:** `feat/EDU-30-academic-reports`
- **Dependencias BD/ramas previas (pendientes de merge en `main`):**
  - `audit_log` → `feat/EDU-21-tenant-audit`
  - Tablas académicas y de calificaciones (`academic_periods`, `groups`, `students`, `enrollments`, `teaching_assignments`, `group_directors`, `grade_scales`, `grading_schemes`, `grading_components`, `grade_records`) → `feat/EDU-27-grading-results`
  - Tablas de asistencia (`class_sessions`, `attendance_records`) → pendiente de migración de datos
  - Permisos `reports.read` y `reports.export` en `seed.py`

*(Esta entrega no crea migraciones Alembic ni modifica `seed.py` ni `frontend/`).*

---

## 1. Endpoints y autorización

### `GET /api/v1/reports/academic`
- **Permiso:** `reports.read` (`institution`, `assignment` o `group`).
- **Query params:**
  - `limit`: `1..100` (default `50`)
  - `offset`: `>= 0` (default `0`)
  - `period_id`, `campus_id`, `shift_id`, `group_id`, `assignment_id`: UUID opcionales.
- **Respuesta `200 OK` (`AcademicReportRowList`):**
  ```json
  {
    "items": [
      {
        "enrollment_id": "11111111-1111-4111-8111-111111111111",
        "assignment_id": "22222222-2222-4222-8222-222222222222",
        "period_id": "33333333-3333-4333-8333-333333333333",
        "final_grade": "3.4",
        "attendance_confirmed": 10,
        "attendance_present_or_late": 9,
        "pending_required_grades": 0
      }
    ],
    "limit": 50,
    "offset": 0,
    "total": 1
  }
  ```

### `GET /api/v1/reports/academic/export`
- **Permisos:** exige **ambos** `reports.read` **y** `reports.export` con intersección de alcance válida (`institution` cubre `group` y `assignment`).
- **Mismos filtros** que `GET /api/v1/reports/academic` (límite de seguridad: `10 000` filas).
- **Headers de respuesta:**
  - `Content-Type: text/csv; charset=utf-8`
  - `Content-Disposition: attachment; filename="academic-report.csv"`
  - `Cache-Control: private, no-store`
- **Seguridad:**
  - Neutralización contra **CSV injection**: cualquier celda que inicie con `=`, `+`, `-`, `@`, `\t`, `\r` o `\n` (incluso tras espacios iniciales) se prefija con `'`.
  - Auditoría obligatoria: registra `report.export` en `audit_log` con `actor_user_id`, `institution_id`, `request_id`, `row_count` y los UUIDs de filtros aplicados (sin PII).

**Ejemplo de respuesta `200 OK`:**
```csv
enrollment_id,assignment_id,period_id,final_grade,attendance_confirmed,attendance_present_or_late,pending_required_grades
11111111-1111-4111-8111-111111111111,22222222-2222-4222-8222-222222222222,33333333-3333-4333-8333-333333333333,3.4,10,9,0
```

**Errores posibles:** `401 AUTH_REQUIRED`, `403 INSTITUTION_REQUIRED`, `403 FORBIDDEN`, `422 INVALID_INPUT`, `500 INTERNAL_ERROR`.
