
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { changePassword, logout } from '../auth'

const router = useRouter()

const oldPassword = ref('')
const newPassword = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)

async function handleChangePassword() {
  error.value = ''
  success.value = ''
  loading.value = true

  try {
    await changePassword(oldPassword.value, newPassword.value)
    success.value = 'Password changed! Please login with your new password.'

    await logout()
    setTimeout(() => router.push('/login'), 1200)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="container">
    <h1>Change Password</h1>
    <p class="muted">Enter your current and new password.</p>

    <form @submit.prevent="handleChangePassword">
      <label for="oldPassword">Current Password</label>
      <input
        id="oldPassword"
        v-model="oldPassword"
        type="password"
        autocomplete="current-password"
        required
      />

      <label for="newPassword">New Password</label>
      <input
        id="newPassword"
        v-model="newPassword"
        type="password"
        minlength="8"
        maxlength="64"
        autocomplete="new-password"
        required
      />

      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">{{ success }}</p>

      <button type="submit" :disabled="loading">
        {{ loading ? 'Updating...' : 'Change Password' }}
      </button>
    </form>
  </main>
</template>
