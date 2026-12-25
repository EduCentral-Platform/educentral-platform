import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Navigate } from 'react-router'
import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { isApiError } from '../../lib/api/apiClient'
import {
  assignmentErrorText,
  assignmentActions,
  getAssignment,
  listAssignments,
  listGroups,
  listSubjects,
  listTeacherMemberships,
  requiresLogin,
} from './assignments.api'
import { useAssignmentsSession } from './useAssignmentsSession'
import { assignmentCreateSchema, type Assignment, type AssignmentCreate } from './assignments.types'
import './assignments.css'

const formSchema = assignmentCreateSchema.safeExtend({ end_date: z.iso.date().or(z.literal('')) })
type FormValues = z.infer<typeof formSchema>
const now = new Date()
const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`

function dateLabel(value: string | null) {
  if (!value) return 'Sin fecha final'
  return new Intl.DateTimeFormat('es-CO', { dateStyle: 'medium', timeZone: 'UTC' }).format(
    new Date(`${value}T12:00:00Z`),
  )
}

function Notice({
  title,
  children,
  retry,
}: {
  title: string
  children: string
  retry?: () => void
}) {
  return (
    <section className="assignment-notice">
      <div role="status">
        <h2>{title}</h2>
        <p>{children}</p>
      </div>
      {retry && (
        <button className="assignment-secondary" onClick={retry}>
          Reintentar
        </button>
      )}
    </section>
  )
}

function AssignmentForm({
  assignment,
  teachers,
  groups,
  subjects,
  csrfToken,
  close,
  saved,
}: {
  assignment: Assignment | null
  teachers: Awaited<ReturnType<typeof listTeacherMemberships>>
  groups: Awaited<ReturnType<typeof listGroups>>
  subjects: Awaited<ReturnType<typeof listSubjects>>
  csrfToken: string
  close: () => void
  saved: (message: string) => void
}) {
  const client = useQueryClient()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const [failure, setFailure] = useState('')
  const [confirmDeactivate, setConfirmDeactivate] = useState(false)
  const actions = assignmentActions(csrfToken)
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(formSchema),
    defaultValues: assignment
      ? {
          teacher_membership_id: assignment.teacher_membership_id,
          group_id: assignment.group_id,
          subject_id: assignment.subject_id,
          start_date: assignment.start_date,
          end_date: assignment.end_date ?? '',
        }
      : {
          teacher_membership_id: '',
          group_id: '',
          subject_id: '',
          start_date: today,
          end_date: '',
        },
  })

  useEffect(() => {
    const dialog = dialogRef.current
    dialog?.showModal()
    return () => dialog?.close()
  }, [])

  async function submit(values: FormValues) {
    setFailure('')
    try {
      if (assignment) {
        if (values.end_date === assignment.end_date || (!values.end_date && !assignment.end_date)) {
          setFailure('No hay cambios para guardar.')
          return
        }
        await actions.updateEndDate(assignment.id, { end_date: values.end_date || null })
        saved('Vigencia de la asignación actualizada.')
      } else {
        const payload: AssignmentCreate = {
          teacher_membership_id: values.teacher_membership_id,
          group_id: values.group_id,
          subject_id: values.subject_id,
          start_date: values.start_date,
          ...(values.end_date ? { end_date: values.end_date } : {}),
        }
        await actions.create(payload)
        saved('Asignación creada correctamente.')
      }
      await client.invalidateQueries({ queryKey: ['assignments'] })
    } catch (error) {
      setFailure(assignmentErrorText(error))
    }
  }

  async function deactivate() {
    if (!assignment) return
    setFailure('')
    try {
      await actions.deactivate(assignment.id)
      await client.invalidateQueries({ queryKey: ['assignments'] })
      saved('Asignación desactivada.')
    } catch (error) {
      setFailure(assignmentErrorText(error))
      if (isApiError(error) && error.status === 403) {
        void client.invalidateQueries({ queryKey: ['users-session'] })
      }
    }
  }

  return (
    <dialog
      ref={dialogRef}
      className="assignment-dialog"
      aria-labelledby="assignment-dialog-title"
      onCancel={(event) => {
        event.preventDefault()
        if (!isSubmitting) close()
      }}
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !isSubmitting) close()
      }}
    >
      <div className="assignment-dialog-heading">
        <div>
          <span className="assignment-eyebrow">Asignaciones</span>
          <h2 id="assignment-dialog-title">{assignment ? 'Editar vigencia' : 'Asignar docente'}</h2>
        </div>
        <button
          type="button"
          className="assignment-close"
          aria-label="Cerrar"
          onClick={close}
          disabled={isSubmitting}
        >
          ×
        </button>
      </div>
      <form onSubmit={(event) => void handleSubmit(submit)(event)} noValidate>
        <label>
          Docente
          <select
            {...register('teacher_membership_id')}
            disabled={!!assignment || isSubmitting}
            aria-invalid={!!errors.teacher_membership_id}
          >
            <option value="">Selecciona una membresía</option>
            {teachers
              .filter(
                (teacher) =>
                  teacher.status === 'active' || teacher.id === assignment?.teacher_membership_id,
              )
              .map((teacher) => (
                <option key={teacher.id} value={teacher.id}>
                  {teacher.full_name} · {teacher.email}
                </option>
              ))}
          </select>
        </label>
        {errors.teacher_membership_id && (
          <p className="assignment-field-error" role="alert">
            Selecciona una membresía docente.
          </p>
        )}
        <label>
          Grupo
          <select
            {...register('group_id')}
            disabled={!!assignment || isSubmitting}
            aria-invalid={!!errors.group_id}
          >
            <option value="">Selecciona un grupo</option>
            {groups
              .filter((group) => group.status === 'active' || group.id === assignment?.group_id)
              .map((group) => (
                <option key={group.id} value={group.id}>
                  {group.name}
                </option>
              ))}
          </select>
        </label>
        {errors.group_id && (
          <p className="assignment-field-error" role="alert">
            Selecciona un grupo activo.
          </p>
        )}
        <label>
          Materia
          <select
            {...register('subject_id')}
            disabled={!!assignment || isSubmitting}
            aria-invalid={!!errors.subject_id}
          >
            <option value="">Selecciona una materia</option>
            {subjects
              .filter(
                (subject) => subject.status === 'active' || subject.id === assignment?.subject_id,
              )
              .map((subject) => (
                <option key={subject.id} value={subject.id}>
                  {subject.name} · {subject.code}
                </option>
              ))}
          </select>
        </label>
        {errors.subject_id && (
          <p className="assignment-field-error" role="alert">
            Selecciona una materia activa.
          </p>
        )}
        <div className="assignment-date-grid">
          <label>
            Desde
            <input
              type="date"
              {...register('start_date')}
              disabled={!!assignment || isSubmitting}
              aria-invalid={!!errors.start_date}
            />
          </label>
          <label>
            Hasta (opcional)
            <input
              type="date"
              {...register('end_date')}
              disabled={isSubmitting}
              min={assignment?.start_date}
              aria-invalid={!!errors.end_date}
            />
          </label>
        </div>
        {errors.end_date && (
          <p className="assignment-field-error" role="alert">
            {errors.end_date.message}
          </p>
        )}
        {!assignment && (
          <p className="assignment-form-hint">
            El servidor confirma que la membresía seleccionada corresponde a un docente y que grupo
            y materia pertenecen a la institución activa.
          </p>
        )}
        {failure && (
          <p role="alert" className="assignment-error">
            {failure}
          </p>
        )}
        <div className="assignment-actions">
          <button
            type="button"
            className="assignment-secondary"
            onClick={close}
            disabled={isSubmitting}
          >
            Cancelar
          </button>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Guardando…' : assignment ? 'Guardar vigencia' : 'Crear asignación'}
          </button>
        </div>
      </form>
      {assignment && assignment.status === 'active' && (
        <div className="assignment-deactivate">
          {confirmDeactivate ? (
            <>
              <p>
                ¿Desactivar esta asignación? El acceso docente debe dejar de estar vigente según la
                política del servidor.
              </p>
              <button className="assignment-danger" onClick={() => void deactivate()}>
                Confirmar desactivación
              </button>
              <button className="assignment-secondary" onClick={() => setConfirmDeactivate(false)}>
                Volver
              </button>
            </>
          ) : (
            <button className="assignment-danger-link" onClick={() => setConfirmDeactivate(true)}>
              Desactivar asignación
            </button>
          )}
        </div>
      )}
    </dialog>
  )
}

export function AssignmentsPage() {
  const { session, profile, access } = useAssignmentsSession()
  const [offset, setOffset] = useState(0)
  const [groupId, setGroupId] = useState('')
  const [subjectId, setSubjectId] = useState('')
  const [at, setAt] = useState('')
  const [selected, setSelected] = useState<Assignment | null | undefined>()
  const [message, setMessage] = useState('')
  const key = [
    'assignments',
    profile?.user_id,
    profile?.active_institution_id,
    offset,
    groupId,
    subjectId,
    at,
  ]
  const list = useQuery({
    queryKey: key,
    queryFn: ({ signal }) =>
      listAssignments(
        {
          offset,
          group_id: groupId || undefined,
          subject_id: subjectId || undefined,
          at: at || undefined,
        },
        signal,
      ),
    enabled: !!profile && !!access?.assignmentsRead,
    retry: false,
    gcTime: 0,
  })
  const groups = useQuery({
    queryKey: ['assignment-catalog', 'groups', profile?.active_institution_id],
    queryFn: ({ signal }) => listGroups(signal),
    enabled: !!profile && !!access?.catalogRead,
    retry: false,
  })
  const subjects = useQuery({
    queryKey: ['assignment-catalog', 'subjects', profile?.active_institution_id],
    queryFn: ({ signal }) => listSubjects(signal),
    enabled: !!profile && !!access?.catalogRead,
    retry: false,
  })
  const teachers = useQuery({
    queryKey: ['assignment-catalog', 'teachers', profile?.active_institution_id],
    queryFn: ({ signal }) => listTeacherMemberships(signal),
    enabled: !!profile && !!access?.users,
    retry: false,
  })
  const selectedId = selected?.id
  const selectedAssignment = useQuery({
    queryKey: ['assignment-detail', selectedId],
    queryFn: ({ signal }) => getAssignment(selectedId!, signal),
    enabled: !!selectedId,
    retry: false,
    gcTime: 0,
  })
  const listData = list.data
  const groupMap = useMemo(
    () => new Map((groups.data ?? []).map((group) => [group.id, group.name])),
    [groups.data],
  )
  const subjectMap = useMemo(
    () => new Map((subjects.data ?? []).map((subject) => [subject.id, subject.name])),
    [subjects.data],
  )
  const teacherMap = useMemo(
    () => new Map((teachers.data ?? []).map((teacher) => [teacher.id, teacher.full_name])),
    [teachers.data],
  )

  if (requiresLogin(session.error)) return <Navigate to="/login" replace />
  if (requiresLogin(list.error)) return <Navigate to="/login" replace />
  if (
    requiresLogin(selectedAssignment.error) ||
    requiresLogin(groups.error) ||
    requiresLogin(subjects.error) ||
    requiresLogin(teachers.error)
  )
    return <Navigate to="/login" replace />
  if (!session.isPending && session.isError)
    return (
      <main className="assignments-screen">
        <Notice title="No se pudo verificar el acceso">{assignmentErrorText(session.error)}</Notice>
      </main>
    )
  if (session.isPending || !profile)
    return (
      <main className="assignments-screen">
        <p role="status">Verificando acceso…</p>
      </main>
    )
  if (!access?.institution)
    return (
      <main className="assignments-screen">
        <Notice title="Sin institución activa">
          Necesitas una institución activa para consultar asignaciones.
        </Notice>
      </main>
    )
  if (!access.assignmentsRead)
    return (
      <main className="assignments-screen">
        <Notice title="Acceso restringido">
          Tu sesión no tiene permiso para consultar asignaciones.
        </Notice>
      </main>
    )

  const canManage = access.assignmentsManage
  function finish(text: string) {
    setSelected(undefined)
    setMessage(text)
    void list.refetch()
  }

  return (
    <main className="assignments-screen">
      <header className="assignments-header">
        <div>
          <span className="assignment-eyebrow">Administración · {access.institution.name}</span>
          <h1>
            Asignaciones<span>.</span>
          </h1>
          <p>Vincula docentes con grupos y materias durante una vigencia definida.</p>
        </div>
        {canManage && (
          <button
            onClick={() => {
              setMessage('')
              setSelected(null)
            }}
          >
            Asignar docente <span aria-hidden="true">＋</span>
          </button>
        )}
      </header>
      {message && (
        <p className="assignment-success" role="status">
          {message}
        </p>
      )}
      {canManage && (!access.catalogRead || !access.users) && (
        <Notice title="No están disponibles todos los catálogos">
          Para crear asignaciones se requiere `catalog.read` para grupos y materias, y
          `users.manage` para seleccionar membresías. Solicita esos permisos al administrador.
        </Notice>
      )}
      <section className="assignment-filters" aria-label="Filtros de asignaciones">
        <label>
          Grupo
          <select
            value={groupId}
            onChange={(event) => {
              setGroupId(event.target.value)
              setOffset(0)
            }}
            disabled={!access.catalogRead || groups.isPending}
          >
            <option value="">Todos los grupos</option>
            {groups.data?.map((group) => (
              <option key={group.id} value={group.id}>
                {group.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Materia
          <select
            value={subjectId}
            onChange={(event) => {
              setSubjectId(event.target.value)
              setOffset(0)
            }}
            disabled={!access.catalogRead || subjects.isPending}
          >
            <option value="">Todas las materias</option>
            {subjects.data?.map((subject) => (
              <option key={subject.id} value={subject.id}>
                {subject.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Vigente en
          <input
            type="date"
            value={at}
            onChange={(event) => {
              setAt(event.target.value)
              setOffset(0)
            }}
          />
        </label>
      </section>
      {(groups.isError || subjects.isError) && (
        <p className="assignment-error" role="alert">
          No fue posible cargar filtros académicos.{' '}
          {assignmentErrorText(groups.error ?? subjects.error)}
        </p>
      )}
      {list.isPending ? (
        <p role="status">Cargando asignaciones…</p>
      ) : list.isError ? (
        <Notice title="No se pudieron cargar las asignaciones" retry={() => void list.refetch()}>
          {assignmentErrorText(list.error)}
        </Notice>
      ) : !listData?.items.length ? (
        <Notice title="No hay asignaciones para mostrar">
          {groupId || subjectId || at
            ? 'Prueba con otros filtros o crea una nueva asignación.'
            : 'Cuando existan asignaciones autorizadas, aparecerán aquí.'}
        </Notice>
      ) : (
        <>
          <div className="assignment-list-heading">
            <strong>
              {listData.total} {listData.total === 1 ? 'asignación' : 'asignaciones'}
            </strong>
            <span>Solo se muestran filas autorizadas por el servidor.</span>
          </div>
          <ul className="assignment-list">
            {listData.items.map((assignment) => (
              <li key={assignment.id}>
                <button
                  className="assignment-row"
                  onClick={() => {
                    setMessage('')
                    setSelected(assignment)
                  }}
                  aria-label={`Ver asignación de ${teacherMap.get(assignment.teacher_membership_id) ?? 'docente'} en ${groupMap.get(assignment.group_id) ?? 'grupo'}`}
                >
                  <span className="assignment-person">
                    <strong>
                      {teacherMap.get(assignment.teacher_membership_id) ?? 'Docente asignado'}
                    </strong>
                    <span>
                      {groupMap.get(assignment.group_id) ?? 'Grupo'} ·{' '}
                      {subjectMap.get(assignment.subject_id) ?? 'Materia'}
                    </span>
                  </span>
                  <span className="assignment-dates">
                    {dateLabel(assignment.start_date)} – {dateLabel(assignment.end_date)}
                  </span>
                  <span className={`assignment-status ${assignment.status}`}>
                    {assignment.status === 'active' ? 'Activa' : 'Inactiva'}
                  </span>
                  <span aria-hidden="true">→</span>
                </button>
              </li>
            ))}
          </ul>
          {(offset > 0 || listData.total > listData.limit) && (
            <nav className="assignment-pagination" aria-label="Paginación">
              <button
                className="assignment-secondary"
                disabled={!offset}
                onClick={() => setOffset(Math.max(0, offset - listData.limit))}
              >
                Anterior
              </button>
              <span>
                {offset + 1}–{Math.min(offset + listData.items.length, listData.total)} de{' '}
                {listData.total}
              </span>
              <button
                className="assignment-secondary"
                disabled={offset + listData.limit >= listData.total}
                onClick={() => setOffset(offset + listData.limit)}
              >
                Siguiente
              </button>
            </nav>
          )}
        </>
      )}
      {selected !== undefined &&
        canManage &&
        (selected && selectedAssignment.isError ? (
          <Notice title="No se pudo consultar esta asignación">
            {assignmentErrorText(selectedAssignment.error)}
          </Notice>
        ) : selected && !selectedAssignment.data ? (
          <p role="status">Consultando asignación…</p>
        ) : !groups.data || !subjects.data || !teachers.data ? (
          <Notice title="No se puede abrir el formulario">
            Carga los catálogos de grupos, materias y membresías autorizadas antes de continuar.
          </Notice>
        ) : (
          <AssignmentForm
            assignment={selected ? (selectedAssignment.data ?? selected) : null}
            groups={groups.data}
            subjects={subjects.data}
            teachers={teachers.data}
            csrfToken={profile.csrf_token}
            close={() => setSelected(undefined)}
            saved={finish}
          />
        ))}
    </main>
  )
}
