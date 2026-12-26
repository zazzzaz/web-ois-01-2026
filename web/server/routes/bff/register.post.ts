export default defineEventHandler(async (event) => {
  const body = await readBody<{ email?: string, full_name?: string, password?: string }>(event)

  const created = await callApi(event, '/api/auth/register', {
    method: 'POST',
    body,
  })
  if (created.status !== 201) {
    setResponseStatus(event, created.status)
    return created.data ?? null
  }

  const loggedIn = await callApi(event, '/api/auth/login', {
    method: 'POST',
    body: { email: body?.email, password: body?.password },
  })
  if (loggedIn.status !== 201 && loggedIn.status !== 200) {
    setResponseStatus(event, 502)
    return {
      detail: 'Аккаунт создан, но автоматический вход не удался. Пожалуйста, войдите со своим паролем.',
      registered: true,
    }
  }

  setResponseStatus(event, 201)
  return loggedIn.data ?? created.data
})
