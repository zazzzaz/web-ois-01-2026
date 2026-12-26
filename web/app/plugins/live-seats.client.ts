import type { LiveSeatEntry } from '~/composables/useLiveSeats'

type SeatMsg = {
  event_id: number
  free_seats: number
  status?: string
}

export default defineNuxtPlugin(() => {
  const live = useLiveSeats()
  const connection = useLiveConnection()

  let source: EventSource | null = null
  let hideTimer: ReturnType<typeof setTimeout> | undefined

  function applyItem(item: SeatMsg) {
    const prev = live.value[item.event_id]
    live.value = {
      ...live.value,
      [item.event_id]: {
        free_seats: item.free_seats,
        status: item.status ?? prev?.status,
      },
    }
  }

  function openStream() {
    if (source && source.readyState !== EventSource.CLOSED) return

    connection.value = 'reconnecting'
    const es = new EventSource('/api/live/seats')
    source = es

    es.addEventListener('open', () => {
      if (es.readyState === EventSource.OPEN) {
        connection.value = 'connected'
      }
    })

    es.addEventListener('error', () => {
      connection.value = es.readyState === EventSource.OPEN ? 'connected' : 'reconnecting'
    })

    es.addEventListener('snapshot', (e: MessageEvent) => {
      try {
        const items = JSON.parse(e.data) as SeatMsg[]
        const next: Record<number, LiveSeatEntry> = { ...live.value }
        const snapshotIds = new Set<number>()

        for (const item of items) {
          snapshotIds.add(item.event_id)
          next[item.event_id] = {
            free_seats: item.free_seats,
            status: item.status ?? 'published',
          }
        }

        // Если пока вкладка спала, какое-то опубликованное мероприятие сняли с публикации
        for (const [idStr, entry] of Object.entries(next)) {
          const id = Number(idStr)
          if (!snapshotIds.has(id) && entry.status === 'published') {
            next[id] = { free_seats: 0, status: 'cancelled' }
          }
        }

        live.value = next
      }
      catch {}
    })

    es.addEventListener('seats', (e: MessageEvent) => {
      try {
        const item = JSON.parse(e.data) as SeatMsg
        applyItem(item)
      }
      catch {}
    })
  }

  function closeStream() {
    if (source) {
      source.close()
      source = null
    }
    connection.value = 'paused'
  }

  function onVisibilityChange() {
    if (document.visibilityState === 'hidden') {
      clearTimeout(hideTimer)
      hideTimer = setTimeout(() => {
        closeStream()
      }, 60_000)
    }
    else if (document.visibilityState === 'visible') {
      clearTimeout(hideTimer)
      if (!source || source.readyState === EventSource.CLOSED) {
        openStream()
      }
    }
  }

  openStream()
  document.addEventListener('visibilitychange', onVisibilityChange)
})
