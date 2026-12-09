
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '../auth'

const router = useRouter()

const email = ref('')
const password = ref('')
const phone = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)

async function handleRegister() {
  error.value = ''
  success.value = ''
  loading.value = true

  try {
    await register(email.value, password.value, phone.value)
    success.value = 'Registration successful! Redirecting to login...'

    setTimeout(() => {
      router.push('/login')
    }, 1200)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="container">
    <h1>Create Account</h1>
    <p class="muted">Register a new user account.</p>

    <form @submit.prevent="handleRegister">
      <label for="email">Email</label>
      <input
        id="email"
        v-model="email"
        type="email"
        autocomplete="email"
        required
      />

      <label for="password">Password</label>
      <input
        id="password"
        v-model="password"
        type="password"
        minlength="8"
        maxlength="64"
        autocomplete="new-password"
        required
      />

      <label for="phone">Phone (optional)</label>
      <input
        id="phone"
        v-model="phone"
        type="tel"
        placeholder="+923001234567"
        pattern="^\+?[0-9]{7,15}$"
      />

      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">{{ success }}</p>

      <button type="submit" :disabled="loading">
        {{ loading ? 'Registering...' : 'Register' }}
      </button>
    </form>

    <p class="muted">
      Already registered?
      <RouterLink to="/login">Login here</RouterLink>
    </p>
  </main>
</template>
