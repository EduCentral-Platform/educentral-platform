import { useQuery } from '@tanstack/react-query'
import { useForm, useWatch } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { message, options } from './academic.api'
import { formSchema, rowLabel, type Catalog, type Row, type Resource } from './academic.types'

function Choices({
  resource,
  scope,
  campus,
  field,
  title,
  error,
}: {
  resource: Resource
  scope: string
  campus?: string
  field: ReturnType<ReturnType<typeof useForm>['register']>
  title: string
  error?: string
}) {
  const enabled = resource !== 'shifts' || !!campus
  const query = useQuery({
    queryKey: ['academic', scope, resource, 'options', campus],
    queryFn: ({ signal }) => options(resource, signal, campus),
    enabled,
  })
  return (
    <div>
      <label>
        {title}
        <select aria-label={title} {...field} disabled={!query.data?.length} aria-invalid={!!error}>
          <option value="">
            {!enabled
              ? 'Selecciona una sede'
              : query.isError
                ? 'Sin conexión'
                : query.isPending
                  ? 'Cargando…'
                  : query.data.length
                    ? 'Selecciona…'
                    : 'Sin opciones'}
          </option>
          {query.data?.map((o) => (
            <option key={o.id} value={o.id}>
              {o.label}
            </option>
          ))}
        </select>
      </label>
      {query.isError && (
        <p role="alert">
          {message(query.error)}{' '}
          <button type="button" onClick={() => void query.refetch()}>
            Reintentar
          </button>
        </p>
      )}
      {error && <span role="alert">{error}</span>}
    </div>
  )
}

export function CatalogForm({
  kind,
  row,
  scope,
  onSave,
  pending,
  cancel,
}: {
  kind: Catalog
  row?: Row
  scope: string
  onSave: (body: Record<string, unknown>) => void
  pending: boolean
  cancel: () => void
}) {
  const schema = z.record(z.string(), z.string()).pipe(formSchema(kind, !!row))
  const {
    register,
    handleSubmit,
    control,
    setValue,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: row
      ? Object.fromEntries(Object.entries(row).map(([k, v]) => [k, String(v)]))
      : {},
  })
  const campus = useWatch({ control, name: 'campus_id' })
  function input(key: string, title: string, type = 'text') {
    return (
      <label>
        {title}
        <input aria-label={title} type={type} {...register(key)} aria-invalid={!!errors[key]} />
        {errors[key] && <span role="alert">{errors[key].message}</span>}
      </label>
    )
  }
  function select(key: string, title: string, resource: Resource) {
    return (
      <Choices
        {...{ title, resource, scope }}
        field={register(key, {
          onChange: key === 'campus_id' ? () => setValue('shift_id', '') : undefined,
        })}
        campus={key === 'shift_id' ? campus : undefined}
        error={errors[key]?.message}
      />
    )
  }
  const editing = !!row
  return (
    <form noValidate onSubmit={(e) => void handleSubmit(onSave)(e)}>
      <fieldset disabled={pending} className="grid gap-4 sm:grid-cols-2">
        <legend className="mb-4 font-bold">
          {row ? 'Editar' : 'Crear'}
          {row ? ` · ${rowLabel(row)}` : ''}
        </legend>
        {kind === 'academic-years' ? (
          <>
            {!editing && input('year', 'Año', 'number')}
            {input('start_date', 'Inicio', 'date')}
            {input('end_date', 'Fin', 'date')}
          </>
        ) : (
          input('name', 'Nombre')
        )}
        {kind === 'grade-levels' && input('order_index', 'Orden', 'number')}
        {kind === 'subjects' && !editing && input('code', 'Código')}
        {!editing &&
          (kind === 'groups' || kind === 'periods') &&
          select('academic_year_id', 'Año académico', 'academic-years')}
        {kind === 'groups' && !editing && (
          <>
            {select('grade_level_id', 'Grado', 'grade-levels')}
            {select('campus_id', 'Sede', 'campuses')}
            {select('shift_id', 'Jornada', 'shifts')}
          </>
        )}
        {kind === 'periods' && (
          <>
            {input('start_date', 'Inicio', 'date')}
            {input('end_date', 'Fin', 'date')}
            {input('weight_percent', 'Peso (%)')}
          </>
        )}
        <div className="flex gap-3 sm:col-span-2">
          <button type="submit">{pending ? 'Guardando…' : 'Guardar'}</button>
          <button type="button" onClick={cancel}>
            Cancelar
          </button>
        </div>
      </fieldset>
    </form>
  )
}
