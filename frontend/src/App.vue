
<script setup>
import { auth, logout } from './auth'
import { useRouter } from 'vue-router'

const router = useRouter()
async function doLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <header class="topbar">
    <div class="topbar-inner">
      <RouterLink to="/" class="brand">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor"
             stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
        <span>AI Image <b>Describer</b></span>
      </RouterLink>

      <nav class="links">
        <RouterLink to="/">Home</RouterLink>
        <template v-if="auth.user">
          <RouterLink to="/describe">Describe</RouterLink>
          <RouterLink to="/history">History</RouterLink>
          <RouterLink to="/password">Change password</RouterLink>
        </template>
      </nav>

      <div class="spacer"></div>

      <div v-if="auth.user" class="actions">
        <div class="user-chip">
          <span class="avatar">{{ auth.user.email[0].toUpperCase() }}</span>
          <span class="email">{{ auth.user.email }}</span>
          <span class="badge" :class="auth.user.role">{{ auth.user.role }}</span>
        </div>
        <button class="nav-btn" @click="doLogout">Logout</button>
      </div>
      <div v-else class="actions">
        <RouterLink to="/login" class="nav-btn">Login</RouterLink>
        <RouterLink to="/register" class="btn btn-primary">Get started</RouterLink>
      </div>
    </div>
  </header>

  <main><RouterView /></main>

  <footer class="footer">
    AI Image Describer · Computer Networks Project 01 · ITU Lahore
  </footer>
</template>

<style scoped>
.topbar {
  position: sticky; top: 0; z-index: 50;
  background: linear-gradient(90deg, #0f172a, #1e293b);
  color: #fff; box-shadow: 0 2px 12px rgba(15, 23, 42, .25);
}
.topbar-inner {
  max-width: 1100px; margin: 0 auto; padding: .75rem 1.25rem;
  display: flex; align-items: center; gap: 1.5rem; flex-wrap: wrap;
}
.brand {
  display: flex; align-items: center; gap: .55rem; color: #fff; text-decoration: none;
  font-size: 1.1rem; font-weight: 500; letter-spacing: -0.01em;
}
.brand svg { color: #60a5fa; }
.links { display: flex; gap: .25rem; }
.links a {
  color: #cbd5e1; text-decoration: none; font-size: .92rem; font-weight: 500;
  padding: .45rem .8rem; border-radius: 8px; transition: background .15s, color .15s;
}
.links a:hover { background: rgba(255, 255, 255, .08); color: #fff; }
.links a.router-link-exact-active { background: rgba(96, 165, 250, .18); color: #fff; }
.spacer { flex: 1; }
.actions { display: flex; align-items: center; gap: .75rem; }
.user-chip {
  display: flex; align-items: center; gap: .55rem; padding: .3rem .75rem .3rem .3rem;
  background: rgba(255, 255, 255, .07); border-radius: 999px; font-size: .85rem;
}
.avatar {
  width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center;
  background: var(--primary); color: #fff; font-weight: 700; font-size: .8rem;
}
.email { color: #e2e8f0; max-width: 220px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.badge {
  font-size: .68rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em;
  padding: .15rem .5rem; border-radius: 999px; background: rgba(255, 255, 255, .14); color: #e2e8f0;
}
.badge.admin { background: #f59e0b; color: #1f2937; }
.nav-btn {
  background: transparent; color: #e2e8f0; border: 1px solid rgba(255, 255, 255, .25);
  padding: .5rem 1rem; border-radius: 10px; font-weight: 600; font-size: .9rem;
  text-decoration: none; cursor: pointer;
}
.nav-btn:hover { background: rgba(255, 255, 255, .1); }
.footer {
  text-align: center; padding: 1.5rem 1rem; color: var(--muted); font-size: .85rem;
  border-top: 1px solid var(--border); background: #fff;
}
@media (max-width: 760px) {
  .email { display: none; }
  .topbar-inner { gap: .75rem; }
}
</style>
