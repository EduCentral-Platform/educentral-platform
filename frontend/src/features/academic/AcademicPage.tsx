import { useState } from 'react'
import { Link } from 'react-router'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useUsersSession } from '../users/useUsersSession'
import type { Session } from '../users/users.types'
import { CatalogForm } from './CatalogForm'
import { labels, rowLabel, type Catalog, type Row } from './academic.types'
import { list, message, openPeriod, save } from './academic.api'

type Action =
  { mode: 'form'; row?: Row } | { mode: 'remove'; row: Row } | { mode: 'open'; row: Row }

const statusLabel: Record<string, string> = {
  active: 'Activo',
  inactive: 'Inactivo',
  planned: 'Planificado',
  open: 'Abierto',
  closed: 'Cerrado',
}

export function AcademicPage() {
  const { session, profile, access } = useUsersSession()
  if (session.isPending) return <p role="status">Cargando sesión…</p>
  if (!profile || !access?.catalogRead)
    return (
      <p role="alert">
        {session.error ? message(session.error) : 'Sin acceso a los catálogos.'}{' '}
        <Link to="/login">Iniciar sesión</Link>
      </p>
    )
  const scope = profile.user_id + String(profile.active_institution_id)
  return (
    <main className="min-h-screen scheme-light bg-[#f5f7fa] text-slate-900">
      <div className="mx-auto max-w-5xl p-4 sm:p-10 [&_button]:cursor-pointer [&_button]:rounded-lg [&_button]:border [&_button]:border-slate-300 [&_button]:px-4 [&_button]:py-2 [&_button:disabled]:opacity-50 [&_input]:block [&_input]:w-full [&_input]:rounded-lg [&_input]:border [&_input]:p-3 [&_select]:block [&_select]:w-full [&_select]:rounded-lg [&_select]:border [&_select]:p-3 [&_[role=alert]]:text-red-800">
        <header className="flex flex-wrap justify-between gap-2">
          <Link className="font-bold" to="/">
            EduCentral · Inicio
          </Link>
          {access.institution?.name}
        </header>
        <p className="mt-12 text-xs tracking-widest">ADMINISTRACIÓN</p>
        <h1 className="my-3 text-3xl font-bold">
          Configuración académica<span className="text-blue-700">.</span>
        </h1>
        <p>Parámetros vigentes de la institución.</p>
        <Catalogs
          scope={scope}
          profile={profile}
          catalogManage={access.catalogManage}
          periodManage={access.periodManage}
        />
      </div>
    </main>
  )
}

function Catalogs({
  scope,
  profile,
  catalogManage,
  periodManage,
}: {
  scope: string
  profile: Session
  catalogManage: boolean
  periodManage: boolean
}) {
  const [kind, setKind] = useState<Catalog>('academic-years')
  const [offset, setOffset] = useState(0)
  const [editor, setEditor] = useState<Action>()
  const [success, setSuccess] = useState('')
  const manage = kind === 'periods' ? periodManage : catalogManage
  const client = useQueryClient()
  const query = useQuery({
    queryKey: ['academic', scope, kind, offset],
    queryFn: ({ signal }) => list(kind, offset, signal),
  })
  const mutation = useMutation({
    mutationFn: async (action: Action & { values?: Record<string, unknown> }) => {
      if (action.mode === 'open') {
        return openPeriod(profile.csrf_token, action.row.id, rowVersion(action.row))
      }
      return save(
        kind,
        profile.csrf_token,
        action.row,
        action.mode === 'form' ? action.values : undefined,
      )
    },
    onSuccess: async (_data, action) => {
      setEditor(undefined)
      setSuccess(action.mode === 'open' ? 'Periodo abierto.' : 'Cambios guardados.')
      setOffset(0)
      await client.invalidateQueries({ queryKey: ['academic', scope, kind] })
      if (kind === 'groups' || kind === 'subjects')
        await client.invalidateQueries({
          queryKey: ['assignment-catalog', kind, profile.active_institution_id],
        })
    },
  })
  function reset() {
    mutation.reset()
    setSuccess('')
    setEditor(undefined)
  }
  const pending = mutation.isPending

  return (
    <>
      <nav aria-label="Catálogos" className="my-6 flex flex-wrap gap-2">
        {(Object.keys(labels) as Catalog[]).map((k) => (
          <button
            key={k}
            disabled={pending}
            aria-pressed={kind === k}
            className="aria-pressed:bg-slate-900 aria-pressed:text-white"
            onClick={() => {
              reset()
              setKind(k)
              setOffset(0)
            }}
          >
            {labels[k]}
          </button>
        ))}
      </nav>
      <section className="rounded-2xl bg-white p-5 shadow-sm">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-xl font-bold">{labels[kind]}</h2>
          {manage && !editor && (
            <button
              disabled={pending}
              className="bg-blue-700 text-white"
              onClick={() => {
                reset()
                setEditor({ mode: 'form' })
              }}
            >
              + Crear
            </button>
          )}
        </div>
        {mutation.isError && <p role="alert">{message(mutation.error)}</p>}
        {success && <p role="status">{success}</p>}
        {editor && manage ? (
          editor.mode === 'remove' ? (
            <div role="group" aria-label="Confirmar desactivación">
              ¿Desactivar {rowLabel(editor.row)}?{' '}
              <button
                disabled={pending}
                onClick={() => mutation.mutate({ ...editor, mode: 'remove' })}
              >
                Confirmar
              </button>{' '}
              <button disabled={pending} onClick={reset}>
                Cancelar
              </button>
            </div>
          ) : editor.mode === 'open' ? (
            <div role="group" aria-label="Confirmar apertura">
              ¿Abrir {rowLabel(editor.row)}? Verifica que los pesos vigentes sumen 100 %.{' '}
              <button disabled={pending} onClick={() => mutation.mutate({ ...editor })}>
                Confirmar apertura
              </button>{' '}
              <button disabled={pending} onClick={reset}>
                Cancelar
              </button>
            </div>
          ) : (
            <CatalogForm
              kind={kind}
              row={editor.row}
              scope={scope}
              pending={pending}
              cancel={reset}
              onSave={(values) => mutation.mutate({ mode: 'form', row: editor.row, values })}
            />
          )
        ) : query.isError ? (
          <p role="alert">
            {message(query.error)} <button onClick={() => void query.refetch()}>Reintentar</button>
          </p>
        ) : query.isPending ? (
          <p role="status">Cargando…</p>
        ) : (
          <>
            {!query.data.items.length && <p>Sin registros.</p>}
            <ul>
              {query.data.items.map((row) => {
                const editable = row.status === 'active' || row.status === 'planned'
                return (
                  <li
                    key={row.id}
                    className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 py-4"
                  >
                    <div className="min-w-0 wrap-anywhere">
                      <strong>{rowLabel(row)}</strong> ·{' '}
                      {'year' in row
                        ? row.start_date + ' — ' + row.end_date
                        : 'code' in row
                          ? row.code
                          : 'order_index' in row
                            ? 'Orden ' + String(row.order_index)
                            : 'weight_percent' in row
                              ? row.start_date +
                                ' — ' +
                                row.end_date +
                                ' · ' +
                                row.weight_percent +
                                '% · v' +
                                String(row.version)
                              : ''}
                      <p className="text-sm text-slate-600">
                        {statusLabel[row.status] ?? row.status}
                      </p>
                    </div>
                    {manage && (
                      <div className="flex flex-wrap gap-2">
                        {editable && (
                          <>
                            <button
                              disabled={pending}
                              onClick={() => {
                                reset()
                                setEditor({ mode: 'form', row })
                              }}
                            >
                              Editar
                            </button>
                            <button
                              disabled={pending}
                              onClick={() => {
                                reset()
                                setEditor({ mode: 'remove', row })
                              }}
                            >
                              Desactivar
                            </button>
                          </>
                        )}
                        {kind === 'periods' && periodManage && row.status === 'planned' && (
                          <button
                            disabled={pending}
                            onClick={() => {
                              reset()
                              setEditor({ mode: 'open', row })
                            }}
                          >
                            Abrir
                          </button>
                        )}
                      </div>
                    )}
                  </li>
                )
              })}
            </ul>
            {(offset > 0 || query.data.total > 50) && (
              <div className="flex flex-wrap gap-2">
                <button disabled={!offset || pending} onClick={() => setOffset(offset - 50)}>
                  Anterior
                </button>
                <button
                  disabled={offset + 50 >= query.data.total || pending}
                  onClick={() => setOffset(offset + 50)}
                >
                  Siguiente
                </button>
              </div>
            )}
          </>
        )}
      </section>
    </>
  )
}

function rowVersion(row: Row) {
  if ('version' in row) return row.version
  throw new Error('El registro no tiene versión para abrir.')
}
