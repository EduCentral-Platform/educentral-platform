-- EDU-27 (HU-013) · Consulta SQL canónica de cálculo ponderado y faltantes.
--
-- Requiere contexto RLS previo en la transacción:
--   SELECT set_config('app.institution_id', :institution_id::text, true);
--
-- Parámetros nombrados (SQLAlchemy / psycopg):
--   :institution_id  uuid     Institución activa derivada de la sesión
--   :scheme_id       uuid     Identificador del esquema de calificación
--   :limit           integer  Tamaño de página (1..100, default 50)
--   :offset          integer  Desplazamiento (>= 0, default 0)
--
-- Garantías:
--   1. Aritmética exacta con NUMERIC; redondeo ROUND(..., precision) solo al final.
--      PostgreSQL ROUND(numeric, int) usa redondeo half-away-from-zero, equivalente
--      a ROUND_HALF_UP de Python Decimal para valores no negativos.
--   2. NULL y filas ausentes en grade_records se tratan como faltantes, nunca como 0.
--   3. Si falta algún componente obligatorio (o el esquema no tiene componentes),
--      status = 'incomplete' y final_grade = NULL.
--   4. Elegibilidad por intersección cerrada [period] ∩ [teaching_assignment] ∩ [enrollment].

WITH scheme_ctx AS (
    SELECT
        gs.institution_id,
        gs.id AS scheme_id,
        gs.version,
        sc.precision,
        ta.group_id,
        GREATEST(ap.start_date, ta.start_date) AS window_start,
        LEAST(ap.end_date, COALESCE(ta.end_date, ap.end_date)) AS window_end
    FROM grading_schemes gs
    JOIN grade_scales sc
      ON sc.institution_id = gs.institution_id
     AND sc.id = gs.scale_id
    JOIN academic_periods ap
      ON ap.institution_id = gs.institution_id
     AND ap.id = gs.period_id
    JOIN teaching_assignments ta
      ON ta.institution_id = gs.institution_id
     AND ta.id = gs.assignment_id
    WHERE gs.institution_id = :institution_id
      AND gs.id = :scheme_id
),
components AS (
    SELECT
        gc.institution_id,
        gc.scheme_id,
        gc.id AS component_id,
        gc.weight,
        gc.required,
        gc.position
    FROM grading_components gc
    JOIN scheme_ctx ctx
      ON ctx.institution_id = gc.institution_id
     AND ctx.scheme_id = gc.scheme_id
),
eligible_enrollments AS (
    SELECT
        e.id AS enrollment_id,
        st.last_name,
        st.first_name,
        e.start_date,
        ctx.precision
    FROM enrollments e
    JOIN scheme_ctx ctx
      ON ctx.institution_id = e.institution_id
     AND ctx.group_id = e.group_id
    JOIN students st
      ON st.institution_id = e.institution_id
     AND st.id = e.student_id
    WHERE ctx.window_start <= ctx.window_end
      AND e.start_date <= ctx.window_end
      AND (e.end_date IS NULL OR e.end_date >= ctx.window_start)
),
aggregated AS (
    SELECT
        ee.enrollment_id,
        ee.last_name,
        ee.first_name,
        ee.start_date,
        ee.precision,
        COUNT(c.component_id) AS component_count,
        COALESCE(
            ARRAY_AGG(c.component_id ORDER BY c.position ASC, c.component_id::text ASC)
                FILTER (WHERE c.required AND gr.value IS NULL),
            ARRAY[]::uuid[]
        ) AS missing_required_component_ids,
        COALESCE(
            SUM(gr.value * c.weight) FILTER (WHERE gr.value IS NOT NULL),
            0::numeric
        ) AS weighted_sum
    FROM eligible_enrollments ee
    LEFT JOIN components c
      ON TRUE
    LEFT JOIN grade_records gr
      ON gr.institution_id = c.institution_id
     AND gr.component_id = c.component_id
     AND gr.enrollment_id = ee.enrollment_id
    GROUP BY
        ee.enrollment_id,
        ee.last_name,
        ee.first_name,
        ee.start_date,
        ee.precision
)
SELECT
    enrollment_id,
    CASE
        WHEN component_count = 0 OR cardinality(missing_required_component_ids) > 0
            THEN NULL::numeric
        ELSE ROUND(weighted_sum / 100::numeric, precision)
    END AS final_grade,
    CASE
        WHEN component_count = 0 OR cardinality(missing_required_component_ids) > 0
            THEN 'incomplete'
        ELSE 'complete'
    END AS status,
    missing_required_component_ids
FROM aggregated
ORDER BY last_name ASC, first_name ASC, start_date ASC, enrollment_id ASC
LIMIT :limit
OFFSET :offset;
