
import { reactive } from 'vue'
import { api } from './api'

export const auth = reactive({
  user: null,
  loaded: false,
})

export async function loadUser() {
  try {
    const response = await api('/auth/me')
    auth.user = response.data
  } catch {
    auth.user = null
  } finally {
    auth.loaded = true
  }

  return auth.user
}

export async function login(email, password) {
  const response = await api('/auth/login', {
    method: 'POST',
    body: { email, password },
  })

  auth.user = response.data
  auth.loaded = true

  return response.data
}

export async function register(email, password, phone = null) {
  const response = await api('/auth/register', {
    method: 'POST',
    body: { email, password, phone: phone || null },
  })

  return response.data
}

export async function changePassword(old_password, new_password) {
  return api('/auth/change-password', {
    method: 'POST',
    body: { old_password, new_password },
  })
}

export async function logout() {
  try {
    await api('/auth/logout', { method: 'POST' })
  } finally {
    auth.user = null
    auth.loaded = true
  }
}
