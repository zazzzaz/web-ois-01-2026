<script setup lang="ts">
type PublicParticipant = {
  user_id: number
  full_name: string
  created_at: string
}

const props = defineProps<{ eventId: number }>()

const { data: participants, status } = await useFetch<PublicParticipant[]>(
  () => `/bff/events/${props.eventId}/participants`,
  { server: false },
)
</script>

<template>
  <section class="participants">
    <h2>Участники ({{ participants?.length ?? 0 }})</h2>
    <p v-if="status === 'pending'">Загружаем список…</p>
    <p v-else-if="!participants?.length" class="empty">Пока никто не записался.</p>
    <ol v-else>
      <li v-for="p in participants" :key="p.user_id">
        <span>{{ p.full_name }}</span>
        <span> — {{ formatDate(p.created_at) }}</span>
      </li>
    </ol>
  </section>
</template>
