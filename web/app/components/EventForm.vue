<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'

const props = defineProps<{
  event?: EventItem
  clubs: Club[]
  rooms: Room[]
}>()

const onlyClub = props.clubs.length === 1 ? props.clubs[0]!.id : null

function splitTyumenDateTime(iso?: string): { date: string, time: string } {
  if (!iso) return { date: '', time: '' }
  const dt = new Date(iso)
  const date = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Yekaterinburg' }).format(dt)
  const time = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Yekaterinburg',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).format(dt)
  return { date, time }
}

const initialStart = splitTyumenDateTime(props.event?.starts_at)
const initialEnd = splitTyumenDateTime(props.event?.ends_at)

const form = reactive({
  title: props.event?.title ?? '',
  description: props.event?.description ?? '',
  club_id: (props.event?.club_id ?? onlyClub) as number | null,
  room_id: (props.event?.room_id ?? null) as number | null,
  date: initialStart.date,
  start: initialStart.time || '18:00',
  end: initialEnd.time || '20:00',
  capacity: props.event?.capacity ?? 30,
})

const room = computed(() => props.rooms.find(r => r.id === form.room_id))
const isEdit = computed(() => Boolean(props.event))

const error = ref('')
const pending = ref(false)

const tyumen = (date: string, time: string) => `${date}T${time}:00+05:00`

async function submit() {
  error.value = ''
  pending.value = true
  try {
    if (props.event) {
      const updated = await $fetch<EventItem>(`/bff/events/${props.event.id}`, {
        method: 'PATCH',
        body: {
          title: form.title,
          description: form.description,
          room_id: form.room_id,
          starts_at: tyumen(form.date, form.start),
          ends_at: tyumen(form.date, form.end),
          capacity: form.capacity,
        },
      })
      await navigateTo(`/events/${updated.id}`)
    }
    else {
      const created = await $fetch<EventItem>('/bff/events', {
        method: 'POST',
        body: {
          title: form.title,
          description: form.description,
          club_id: form.club_id,
          room_id: form.room_id,
          starts_at: tyumen(form.date, form.start),
          ends_at: tyumen(form.date, form.end),
          capacity: form.capacity,
        },
      })
      await navigateTo(`/events/${created.id}`)
    }
  }
  catch (e) {
    error.value = apiErrorMessage(e)
  }
  finally {
    pending.value = false
  }
}
</script>

<template>
  <form class="form form--wide" @submit.prevent="submit">
    <h1>{{ isEdit ? 'Редактирование мероприятия' : 'Новое мероприятие' }}</h1>

    <label class="field">
      <span>Название</span>
      <input v-model.trim="form.title" required minlength="3" maxlength="200">
    </label>

    <label class="field">
      <span>Описание</span>
      <textarea v-model.trim="form.description" rows="4" maxlength="5000" />
    </label>

    <div class="form__row">
      <label class="field">
        <span>Клуб</span>
        <select v-model.number="form.club_id" required :disabled="isEdit">
          <option :value="null" disabled>Выберите клуб</option>
          <option v-for="club in clubs" :key="club.id" :value="club.id">{{ club.name }}</option>
        </select>
      </label>
      <label class="field">
        <span>Аудитория</span>
        <select v-model.number="form.room_id" required>
          <option :value="null" disabled>Выберите аудиторию</option>
          <option v-for="r in rooms" :key="r.id" :value="r.id">{{ r.name }} — до {{ r.capacity }} мест</option>
        </select>
      </label>
    </div>

    <div class="form__row">
      <label class="field">
        <span>Дата</span>
        <input v-model="form.date" type="date" required>
      </label>
      <label class="field">
        <span>Начало</span>
        <input v-model="form.start" type="time" required>
      </label>
      <label class="field">
        <span>Конец</span>
        <input v-model="form.end" type="time" required>
      </label>
      <label class="field">
        <span>Мест</span>
        <input v-model.number="form.capacity" type="number" required min="1" :max="room?.capacity ?? 1000">
      </label>
    </div>

    <p class="form__hint">
      {{ isEdit ? 'Время — по Тюмени.' : 'Время — по Тюмени. После создания мероприятие уходит на модерацию.' }}
    </p>
    <p v-if="error" class="form__error" role="alert">{{ error }}</p>
    <button class="button" :disabled="pending">
      {{ pending ? 'Сохраняем…' : (isEdit ? 'Сохранить' : 'Создать') }}
    </button>
  </form>
</template>
