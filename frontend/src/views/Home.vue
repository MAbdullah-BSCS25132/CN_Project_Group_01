
<script setup>
import { auth } from '../auth'
</script>

<template>
  <main class="container">
    <h1>Welcome to CN Project</h1>

    <template v-if="auth.user">
      <p>You are logged in successfully.</p>
      <p><strong>Email:</strong> {{ auth.user.email }}</p>
      <p><strong>Role:</strong> {{ auth.user.role }}</p>
      <p class="success">Authentication is working!</p>
    </template>

    <template v-else>
      <p>Welcome! Please login or register to continue.</p>
      <p class="muted">You are currently browsing as a guest.</p>
    </template>
  </main>
</template>
