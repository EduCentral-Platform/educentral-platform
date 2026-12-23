import { useState } from 'react'
import { Link } from 'react-router'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useUsersSession } from '../users/useUsersSession'
import type { Session } from '../users/users.types'
import { CatalogForm } from './CatalogForm'
import { labels, type Catalog, type Row } from './academic.types'
import { list, message, save } from './academic.api'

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
        <Catalogs key={scope} {...{ scope, profile }} />
      </div>
    </main>
  )
}

function Catalogs({ scope, profile }: { scope: string; profile: Session }) {
  const [kind, setKind] = useState<Catalog>('grade-levels')
  const [offset, setOffset] = useState(0)
  const [editor, setEditor] = useState<{ row?: Row; remove?: boolean }>()
  const manage = profile.effective_grants.some(
    (g) =>
      g.scope === 'institution' &&
      g.permission_code === (kind === 'periods' ? 'period.manage' : 'catalog.manage'),
  )
  const client = useQueryClient()
  const query = useQuery({
    queryKey: ['academic', scope, kind, offset],
    queryFn: ({ signal }) => list(kind, offset, signal),
  })
  const mutation = useMutation({
    mutationFn: (values?: Record<string, unknown>) =>
      save(kind, profile.csrf_token, editor?.row, values),
    onSuccess: async () => {
      setEditor(undefined)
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
                setEditor({})
              }}
            >
              + Crear
            </button>
          )}
        </div>
        {mutation.isError && <p role="alert">{message(mutation.error)}</p>}
        {mutation.isSuccess && <p role="status">Cambios guardados.</p>}
        {editor && manage ? (
          editor.remove ? (
            <div>
              ¿Desactivar {editor.row?.name}?{' '}
              <button disabled={pending} onClick={() => mutation.mutate(undefined)}>
                Confirmar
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
              onSave={(v) => mutation.mutate(v)}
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
              {query.data.items.map((row) => (
                <li
                  key={row.id}
                  className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 py-4"
                >
                  <div className="min-w-0 wrap-anywhere">
                    <strong>{row.name}</strong> ·{' '}
                    {'code' in row
                      ? row.code
                      : 'order_index' in row
                        ? 'Orden ' + String(row.order_index)
                        : 'version' in row
                          ? row.start_date + ' — ' + row.end_date + ' · ' + row.weight_percent + '%'
                          : ''}
                    <p className="text-sm text-slate-600">
                      {
                        {
                          active: 'Activo',
                          inactive: 'Inactivo',
                          planned: 'Planificado',
                          open: 'Abierto',
                          closed: 'Cerrado',
                        }[row.status]
                      }
                    </p>
                  </div>
                  {manage && row.status !== 'inactive' && (
                    <div className="flex flex-wrap gap-2">
                      <button
                        disabled={pending}
                        onClick={() => {
                          reset()
                          setEditor({ row })
                        }}
                      >
                        Editar
                      </button>
                      <button
                        disabled={pending}
                        onClick={() => {
                          reset()
                          setEditor({ row, remove: true })
                        }}
                      >
                        Desactivar
                      </button>
                    </div>
                  )}
                </li>
              ))}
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
