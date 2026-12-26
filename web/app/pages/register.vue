<script setup lang="ts">
import type { User } from '~/types/api'

const route = useRoute()
const user = useUser()

const fullName = ref('')
const email = ref('')
const password = ref('')

const fieldErrors = reactive({
  full_name: '',
  email: '',
  password: '',
})
const generalError = ref('')
const pending = ref(false)

const next = computed(() => {
  const value = String(route.query.next ?? '/')
  return value.startsWith('/') && !value.startsWith('//') && !value.startsWith('/\\') ? value : '/'
})

function clearErrors() {
  fieldErrors.full_name = ''
  fieldErrors.email = ''
  fieldErrors.password = ''
  generalError.value = ''
}

function handleRegisterError(e: unknown) {
  const err = e as {
    status?: number
    statusCode?: number
    data?: { detail?: unknown, registered?: boolean }
  }
  const status = err?.status ?? err?.statusCode
  const detail = err?.data?.detail

  if (status === 409) {
    fieldErrors.email = 'Этот email уже зарегистрирован'
    return
  }

  if (status === 422 && Array.isArray(detail)) {
    for (const item of detail) {
      const loc = Array.isArray(item?.loc) ? item.loc : []
      const last = String(loc[loc.length - 1] ?? '')
      if (last === 'password') {
        fieldErrors.password = 'Пароль — не короче 15 символов'
      }
      else if (last === 'email') {
        fieldErrors.email = 'Проверьте адрес почты'
      }
      else if (last === 'full_name') {
        fieldErrors.full_name = 'Укажите имя (от 2 символов)'
      }
    }
    if (!fieldErrors.password && !fieldErrors.email && !fieldErrors.full_name) {
      generalError.value = 'Проверьте правильность заполнения полей'
    }
    return
  }

  if (err?.data?.registered) {
    generalError.value = typeof detail === 'string'
      ? detail
      : 'Аккаунт создан, но войти автоматически не удалось. Перейдите на страницу входа.'
    return
  }

  generalError.value = apiErrorMessage(e)
}

async function submit() {
  clearErrors()
  pending.value = true
  try {
    user.value = await $fetch<User>('/bff/register', {
      method: 'POST',
      body: {
        full_name: fullName.value,
        email: email.value,
        password: password.value,
      },
    })
    await navigateTo(next.value)
  }
  catch (e) {
    handleRegisterError(e)
  }
  finally {
    pending.value = false
  }
}

useSeoMeta({ title: 'Регистрация', robots: 'noindex' })
</script>

<template>
  <form class="form" @submit.prevent="submit">
    <h1>Регистрация</h1>

    <label class="field">
      <span>Имя</span>
      <input v-model.trim="fullName" type="text" autocomplete="name" required minlength="2" maxlength="200">
      <small v-if="fieldErrors.full_name" class="form__error" role="alert">{{ fieldErrors.full_name }}</small>
    </label>

    <label class="field">
      <span>Email</span>
      <input v-model.trim="email" type="email" autocomplete="email" required>
      <small v-if="fieldErrors.email" class="form__error" role="alert">{{ fieldErrors.email }}</small>
    </label>

    <label class="field">
      <span>Пароль</span>
      <input v-model="password" type="password" autocomplete="new-password" required minlength="15" maxlength="128">
      <small v-if="fieldErrors.password" class="form__error" role="alert">{{ fieldErrors.password }}</small>
    </label>

    <p v-if="generalError" class="form__error" role="alert">{{ generalError }}</p>

    <button class="button" :disabled="pending">{{ pending ? 'Регистрируем…' : 'Зарегистрироваться' }}</button>

    <p class="form__hint">
      Уже есть аккаунт?
      <NuxtLink :to="{ path: '/login', query: route.query.next ? { next: route.query.next } : {} }">Войти</NuxtLink>
    </p>
  </form>
</template>
