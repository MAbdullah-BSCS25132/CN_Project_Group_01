
<script setup>
import { useRouter } from 'vue-router'
import { auth, logout } from './auth'

const router = useRouter()

async function handleLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <nav>
    <RouterLink to="/">Home</RouterLink>

    <template v-if="auth.user">
      <span>{{ auth.user.email }} ({{ auth.user.role }})</span>
      <RouterLink to="/records">Records</RouterLink>
      <RouterLink to="/password">Change Password</RouterLink>
      <button @click="handleLogout">Logout</button>
    </template>

    <template v-else>
      <RouterLink to="/login">Login</RouterLink>
      <RouterLink to="/register">Register</RouterLink>
    </template>
  </nav>

  <RouterView />
</template>
