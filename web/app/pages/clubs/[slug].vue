<script setup lang="ts">
import type { Club, EventPage } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()
const slug = computed(() => String(route.params.slug))

const { data: club, error: clubError } = await useFetch<Club>(() => `/api/clubs/slug/${slug.value}`)

if (clubError.value || !club.value) {
  const notFound = clubError.value?.status === 404 || clubError.value?.status === 422 || !club.value
  throw createError({
    status: notFound ? 404 : 502,
    statusText: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого клуба нет' : 'Не удалось загрузить клуб',
    fatal: true,
  })
}

const { data: afisha, error: eventsError } = await useFetch<EventPage>('/api/events', {
  query: computed(() => ({ club_id: club.value?.id, size: 100 })),
})

if (eventsError.value) {
  throw createError({
    status: 502,
    statusText: 'Bad Gateway',
    message: 'Не удалось загрузить мероприятия клуба',
    fatal: true,
  })
}

const description = computed(
  () => club.value?.description || `Мероприятия студенческого клуба «${club.value?.name}».`,
)

useSeoMeta({
  title: () => club.value?.name,
  description,
  ogTitle: () => `${club.value?.name} · WEB-ОИС`,
  ogDescription: description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogUrl: () => `${config.public.siteUrl}/clubs/${slug.value}`,
  ogType: 'website',
  ogLocale: 'ru_RU',
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <div v-if="club">
    <NuxtLink to="/" class="back">← Вся афиша</NuxtLink>
    <h1>{{ club.name }}</h1>
    <p v-if="club.description" class="event__description">{{ club.description }}</p>

    <p v-if="!afisha?.items.length" class="empty">У клуба пока нет мероприятий</p>

    <div v-else class="grid">
      <EventCard v-for="event in afisha.items" :key="event.id" :event="event" />
    </div>
  </div>
</template>
