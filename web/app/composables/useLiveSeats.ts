import type { MaybeRefOrGetter } from 'vue'
import type { EventItem } from '~/types/api'

export type LiveSeatEntry = {
  free_seats: number
  status?: string
}

export type LiveConnectionState = 'connected' | 'reconnecting' | 'paused'

export const useLiveSeats = () => useState<Record<number, LiveSeatEntry>>('live-seats', () => ({}))
export const useLiveConnection = () => useState<LiveConnectionState>('live-connection', () => 'reconnecting')

export function useFreeSeats(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'free_seats' | 'status'>>) {
  const live = useLiveSeats()
  return computed(() => {
    const { id, free_seats, status } = toValue(event)
    const entry = live.value[id]
    if (!entry) return free_seats
    if (entry.status && entry.status !== 'published') return 0
    return entry.free_seats
  })
}

export function useLiveEventStatus(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'status'>>) {
  const live = useLiveSeats()
  return computed(() => {
    const { id, status } = toValue(event)
    return live.value[id]?.status ?? status
  })
}
