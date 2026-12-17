# EDU-27 (HU-013) — Consultas SQL y Reglas de Cálculo Ponderado

Documento técnico de **DATA** y **BACKEND** (con ejemplos de contrato para **FRONTEND**) para el cálculo de notas ponderadas y detección de componentes obligatorios faltantes.

- **Historia:** HU-013 (`EDU-27` en Jira)
- **Rama:** `feat/EDU-27-grading-results`
- **Migración:** `backend/migrations/versions/0004_edu27_grading_schema.py` (`down_revision = 0003_edu15`)
- **Consulta SQL canónica:** `backend/sql/edu27_grading_results.sql`
- **Motor Python (`Decimal`):** `backend/src/educentral/domain/grading.py`

---

## 1. Modelo de datos y restricciones (`CHECK` / `UNIQUE` / RLS)

Basado exactamente en `static/edu10/modelo-oltp.sql` (EDU-10). Todas las tablas académicas y de calificaciones tienen `ENABLE ROW LEVEL SECURITY` y `FORCE ROW LEVEL SECURITY` filtrando por `current_setting('app.institution_id', true)::uuid`.

| Tabla | Restricciones clave | Índices relevantes |
| --- | --- | --- |
| `grade_scales` | `min_value < max_value`, `threshold BETWEEN min_value AND max_value`, `precision BETWEEN 0 AND 2`, valores alineados con `round(v, precision) = v` | PK `(institution_id, id)` |
| `grading_schemes` | `UNIQUE (institution_id, period_id, assignment_id)`, `version > 0`, FKs compuestas a `academic_periods`, `teaching_assignments` y `grade_scales` | `grading_schemes_assignment_idx`, `grading_schemes_scale_idx` |
| `grading_components` | `weight > 0 AND weight <= 100 AND scale(weight) <= 2`, `position > 0`, `UNIQUE (institution_id, scheme_id, name)`, `UNIQUE (institution_id, scheme_id, position)` | PK `(institution_id, id)` |
| `grade_records` | `value IS NULL` o `value BETWEEN -999.99 AND 999.99 AND scale(value) <= 2`, `UNIQUE (institution_id, component_id, enrollment_id)` | `grade_records_enrollment_idx` |
| `enrollments` | `end_date >= start_date`, `status = 'active' OR end_date IS NOT NULL`, `EXCLUDE USING gist` sin solapamiento por estudiante | `enrollments_group_date_idx`, `enrollments_student_idx` |

---

## 2. Reglas de cálculo, precisión y faltantes

1. **Aritmética exacta:** se usa `NUMERIC` en PostgreSQL y `Decimal` en Python. Queda prohibido usar `float`.
2. **Fórmula (Documento Maestro v1.0 §7.2):**
   ```text
   final_grade_raw = SUM(grade_i * weight_i) / 100
   final_grade     = ROUND_HALF_UP(final_grade_raw, grade_scales.precision)
   ```
   - **No hay redondeo intermedio:** se acumula `grade_i * weight_i` exacto y solo se redondea una vez al final.
   - `ROUND_HALF_UP` en Python coincide con `ROUND(numeric, int)` de PostgreSQL (ambos redondean `x.x5` hacia arriba para valores positivos).
   - `-0` / `-0.0` / `-0.00` se normalizan a `0` / `0.0` / `0.00`.
3. **Tratamiento de faltantes (`NULL`):**
   - Una nota ausente (sin fila en `grade_records`) o con `value IS NULL` significa **dato desconocido**, jamás `0` implícito.
   - Si falta al menos un componente con `required = true` (o si el esquema no tiene componentes), el resultado es:
     - `status = "incomplete"`
     - `final_grade = null`
     - `missing_required_component_ids = [...]` ordenado de forma determinista por `(position ASC, id::text ASC)`.
   - Un `0.0` registrado explícitamente **sí** es una nota válida y **no** cuenta como faltante.
   - Un componente opcional (`required = false`) sin nota no bloquea el estado `complete`.
4. **Ventana de elegibilidad de matrículas:**
   - Intersección cerrada entre periodo y asignación:
     `window_start = GREATEST(period.start_date, assignment.start_date)`
     `window_end   = LEAST(period.end_date, COALESCE(assignment.end_date, period.end_date))`
   - Si `window_start > window_end`, la lista de elegibles es vacía (`total = 0`).
   - Una matrícula del grupo es elegible si `enrollment.start_date <= window_end` y `(enrollment.end_date IS NULL OR enrollment.end_date >= window_start)`.
   - Orden estable: `(student.last_name ASC, student.first_name ASC, enrollment.start_date ASC, enrollment.id ASC)`.

---

## 3. Ejemplos reproducibles (`Decimal` y `NUMERIC`)

| Caso | Componentes (peso, obligatorio) | Notas registradas | Precisión | Resultado esperado |
| --- | --- | --- | :---: | --- |
| **CP13** (referencia) | Taller `40%` (sí), Examen `60%` (sí) | `4.0`, `3.0` | `1` | `complete`, `"3.4"` |
| CP13 a 2 decimales | Taller `40%` (sí), Examen `60%` (sí) | `4.00`, `3.00` | `2` | `complete`, `"3.40"` |
| CP13 a 0 decimales | Taller `40%` (sí), Examen `60%` (sí) | `4`, `3` | `0` | `complete`, `"3"` |
| **CP14** (faltante `NULL`) | Taller `40%` (sí), Examen `60%` (sí) | `4.0`, `NULL` | `1` | `incomplete`, `null`, `[examen_id]` |
| Cero explícito | Taller `40%` (sí), Examen `60%` (sí) | `0.0`, `5.0` | `1` | `complete`, `"3.0"` |
| Empate `ROUND_HALF_UP` | Taller `45%` (sí), Examen `55%` (sí) | `4.0`, `3.0` (`3.45`) | `1` | `complete`, `"3.5"` |
| Sin redondeo intermedio | `33.33%`, `33.33%`, `33.34%` (sí) | `3.33`, `3.33`, `3.33` | `2` | `complete`, `"3.33"` |
| Opcional ausente | Oblig. `80%` (sí), Extra `20%` (no) | `5.0`, ausente | `1` | `complete`, `"4.0"` |
| Esquema sin componentes | *(ninguno)* | *(ninguna)* | `1` | `incomplete`, `null`, `[]` |

---

## 4. Validaciones, permisos y errores (`GET /api/v1/grading-schemes/{id}/results`)

- **Permiso:** `grades.read` con alcance `institution`, `assignment` (solo si el actor es el docente de la asignación) o `group` (solo si el actor es director vigente del grupo dentro de la ventana).
- **Aislamiento:** si el esquema no existe, pertenece a otra institución o está fuera del alcance del usuario, se responde **`404 NOT_FOUND`** para no revelar existencia de IDs ajenos.
- **Errores:**
  - `401 AUTH_REQUIRED`: sin sesión válida.
  - `403 INSTITUTION_REQUIRED`: sesión sin institución activa.
  - `403 FORBIDDEN`: sin permiso `grades.read` en alcance válido.
  - `404 NOT_FOUND`: esquema inexistente o fuera de alcance.
  - `422 INVALID_INPUT`: `id` no UUID, `limit` fuera de `1..100` u `offset < 0`.

### Ejemplo de respuesta `200 OK` (para Frontend)

```json
{
  "scheme_id": "8a2f3c10-5b4d-4e9f-9a1b-2c3d4e5f6a7b",
  "version": 1,
  "limit": 50,
  "offset": 0,
  "total": 2,
  "items": [
    {
      "enrollment_id": "11111111-2222-4333-8444-555555555555",
      "final_grade": "3.4",
      "status": "complete",
      "missing_required_component_ids": []
    },
    {
      "enrollment_id": "66666666-7777-4888-9999-aaaaaaaaaaaa",
      "final_grade": null,
      "status": "incomplete",
      "missing_required_component_ids": [
        "bbbbbbbb-cccc-4ddd-8eee-ffffffffffff"
      ]
    }
  ]
}
```

> **Nota para Frontend:** `final_grade` viaja como **texto** (`"3.4"`, `"3.40"`, `"3"`) o `null` para evitar pérdida de precisión en `Number` de JavaScript, cumpliendo el patrón OpenAPI `^-?(0|[1-9][0-9]{0,2})(\.[0-9]{1,2})?$`.

---

## 5. Verificación automatizada

- Unitarias (`backend/tests/test_grading_domain.py`): todos los casos de la tabla de ejemplos.
- Contrato HTTP (`backend/tests/test_grading_api.py`): `401`, `403`, `404`, `422`, paginación y alcances.
- Integración PostgreSQL 16 (`backend/tests/test_grading_postgres_integration.py`):
  - Paridad exacta 1:1 entre `backend/sql/edu27_grading_results.sql` (`NUMERIC` + `ROUND`) y el motor `Decimal` de Python vía `GET /api/v1/grading-schemes/{id}/results` (CP13, CP14, cero explícito y empate `3.45 -> 3.5`).
  - Validación de restricciones `CHECK` en `grade_scales`, `grading_components` y `grade_records`.
  - Aislamiento cruzado A/B entre instituciones.
