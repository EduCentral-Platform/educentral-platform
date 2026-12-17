import { useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { isApiError } from '../../lib/api/apiClient'
import { details, errorText, history, readAttendance, submit } from './attendance.api'
import { permissions, type Correction, type Row } from './attendance.types'
import type { Session } from '../users/users.types'

export function useAttendanceReview(id: string, profile: Session) {
  const access = permissions(profile)
  const key = ['attendance', profile.active_institution_id, profile.user_id, id]
  const options = { gcTime: 0, retry: false, refetchOnReconnect: false }
  const list = useQuery({
    ...options,
    queryKey: key,
    queryFn: ({ signal }) => readAttendance(id, signal),
    enabled: access.read,
  })
  const info = useQuery({
    ...options,
    queryKey: [...key, 'session'],
    queryFn: ({ signal }) => details(id, signal),
    enabled: access.details,
  })
  const [showHistory, setHistory] = useState(false)
  const audit = useQuery({
    ...options,
    queryKey: [...key, 'events'],
    queryFn: ({ signal }) => history(id, signal),
    enabled: access.audit && showHistory && list.data?.status === 'completed',
  })
  const [modal, open] = useState<'confirm' | Row | null>(null)
  const [message, notify] = useState('')
  const [error, setError] = useState<unknown>(null)
  const [busy, setBusy] = useState(false)
  const pending = useRef(false)
  const retry = useRef<{ body: string; key: string } | null>(null)
  const [saved, setSaved] = useState<Awaited<ReturnType<typeof submit>> | null>(null)
  const data = list.data
  const meta = info.isSuccess && info.data.version === data?.version ? info.data : undefined
  const stale =
    !!data &&
    ((!!saved && (data.version < saved.version || data.status !== 'completed')) ||
      (access.details &&
        info.isSuccess &&
        (info.data.version !== data.version ||
          info.data.status !== data.status ||
          (!!info.data.confirmed_at && data.status === 'scheduled'))))
  function select(value: typeof modal) {
    if (pending.current) return
    setError(null)
    notify('')
    open(value)
  }
  async function reload() {
    await Promise.all([
      list.refetch(),
      access.details && info.refetch(),
      access.audit && showHistory && audit.refetch(),
    ])
  }
  async function save(change?: Correction) {
    if (
      !data ||
      info.isFetching ||
      stale ||
      pending.current ||
      !modal ||
      list.isFetching ||
      list.isError
    )
      return
    if (
      change
        ? !access.correct ||
          modal === 'confirm' ||
          change.records[0].enrollment_id !== modal.enrollment_id
        : !access.confirm || modal !== 'confirm'
    )
      return
    pending.current = true
    setBusy(true)
    setError(null)
    try {
      const body = JSON.stringify([data.version, change])
      if (retry.current?.body !== body) retry.current = { body, key: crypto.randomUUID() }
      const response = await submit(data, profile.csrf_token, retry.current.key, change)
      retry.current = null
      setSaved(response)
      open(null)
      notify(change ? 'Corrección guardada.' : 'Asistencia confirmada.')
      await reload()
    } catch (e) {
      if (isApiError(e) && e.status === 409) {
        retry.current = null
        open(null)
        notify(errorText(e))
        await reload()
      } else setError(e)
    } finally {
      pending.current = false
      setBusy(false)
    }
  }
  return {
    list,
    meta,
    access,
    audit,
    showHistory,
    setHistory,
    save,
    busy: busy || info.isFetching,
    modal,
    select,
    message,
    error,
    reload,
    stale,
    confirmedAt: meta?.confirmed_at ?? saved?.confirmed_at,
  }
}
