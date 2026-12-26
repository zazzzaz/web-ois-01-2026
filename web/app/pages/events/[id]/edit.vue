<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'

definePageMeta({ middleware: 'organizer' })
useSeoMeta({ title: 'Редактирование мероприятия', robots: 'noindex' })

const route = useRoute()
const user = useUser()

const [{ data: event, error: eventError }, { data: options, error: optionsError }] = await Promise.all([
  useFetch<EventItem>(() => `/api/events/${route.params.id}`),
  useFetch<{ clubs: Club[], rooms: Room[] }>('/bff/event-form'),
])

if (eventError.value || !event.value) {
  const notFound = eventError.value?.status === 404 || eventError.value?.status === 422 || !event.value
  throw createError({
    status: notFound ? 404 : 502,
    statusText: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого мероприятия нет' : 'Не удалось загрузить мероприятие',
    fatal: true,
  })
}

if (optionsError.value || !options.value) {
  throw createError({
    status: optionsError.value?.status === 401 ? 401 : 403,
    statusText: 'Forbidden',
    message: 'Нет доступа к редактированию',
    fatal: true,
  })
}

const canManage = computed(() => {
  if (!user.value || !event.value) return false
  if (user.value.role === 'admin') return true
  return user.value.role === 'organizer' && options.value!.clubs.some(c => c.id === event.value!.club_id)
})

if (!canManage.value) {
  throw createError({
    status: 403,
    statusText: 'Forbidden',
    message: 'Вы не можете редактировать мероприятия этого клуба',
    fatal: true,
  })
}

const formClubs = computed(() => {
  if (!event.value || !options.value) return []
  return options.value.clubs.some(c => c.id === event.value!.club_id)
    ? options.value.clubs
    : [event.value.club, ...options.value.clubs]
})
</script>

<template>
  <div v-if="event && options">
    <NuxtLink :to="`/events/${event.id}`" class="back">← Назад к мероприятию</NuxtLink>
    <EventForm
      :event="event"
      :clubs="formClubs"
      :rooms="options.rooms"
    />
  </div>
</template>
