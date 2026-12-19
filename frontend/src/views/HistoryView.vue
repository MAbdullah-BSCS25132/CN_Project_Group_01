<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'

const records = ref([])
const loading = ref(true)
const error = ref('')
const query = ref('')
const speakingId = ref(null)

// temporary form (chunk 3 mein hat jayega)
const form = ref({ title: '', category: 'photo', description: '' })
const msg = ref('')

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return records.value
  return records.value.filter(
    (r) => r.title.toLowerCase().includes(q) || r.description.toLowerCase().includes(q),
  )
})

async function load() {
  try {
    records.value = (await api('/records')).data
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function fmt(iso) {
  return new Date(iso).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}

async function remove(id) {
  if (!confirm('Delete this entry?')) return
  error.value = ''
  try {
    await api(`/records/${id}`, { method: 'DELETE' })
    await load()
  } catch (e) {
    error.value = e.message
  }
}

function speak(r) {
  if (!('speechSynthesis' in window)) {
    error.value = 'Speech is not supported in this browser.'
    return
  }
  const synth = window.speechSynthesis
  if (speakingId.value === r.id) {
    synth.cancel()
    speakingId.value = null
    return
  }
  synth.cancel()
  const u = new SpeechSynthesisUtterance(`${r.title}. ${r.description}`)
  u.onend = u.onerror = () => {
    if (speakingId.value === r.id) speakingId.value = null
  }
  speakingId.value = r.id
  synth.speak(u)
}

async function addTest() {
  error.value = ''
  msg.value = ''
  try {
    await api('/records', { method: 'POST', body: { ...form.value, contact_phone: null } })
    msg.value = 'Added.'
    form.value = { title: '', category: 'photo', description: '' }
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
onBeforeUnmount(() => window.speechSynthesis?.cancel())
</script>

<template>
  <div class="page-head">
    <div>
      <h1>History</h1>
      <p class="sub">Everything you have described so far.</p>
    </div>
    <span class="count">{{ records.length }} {{ records.length === 1 ? 'entry' : 'entries' }}</span>
  </div>

  <input v-if="records.length" v-model="query" type="search" class="search"
         placeholder="Search your history…" />

  <p v-if="error" class="error">{{ error }}</p>
  <p v-if="loading" class="muted">Loading…</p>

  <div v-else-if="!records.length" class="empty card">
    <svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor"
         stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" />
      <path d="M21 15l-5-5L5 21" />
    </svg>
    <h3>Nothing here yet</h3>
    <p>Your described images will appear here.</p>
  </div>

  <div v-else class="list">
    <article v-for="r in filtered" :key="r.id" class="item">
      <div class="thumb">
        <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor"
             stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" />
          <path d="M21 15l-5-5L5 21" />
        </svg>
      </div>
      <div class="body">
        <div class="top">
          <h3>{{ r.title }}</h3>
          <span class="tag">{{ r.category }}</span>
        </div>
        <p class="text">{{ r.description }}</p>
        <small class="muted">{{ fmt(r.created_at) }}</small>
      </div>
      <div class="actions">
        <button class="btn-secondary" @click="speak(r)">
          {{ speakingId === r.id ? 'Stop' : 'Listen' }}
        </button>
        <button class="btn-danger" @click="remove(r.id)">Delete</button>
      </div>
    </article>
    <p v-if="!filtered.length" class="muted">No matches.</p>
  </div>

  <details class="quick card">
    <summary>Add a test entry (temporary)</summary>
    <form @submit.prevent="addTest">
      <label>Title <input v-model="form.title" required maxlength="200" /></label>
      <label>Category
        <select v-model="form.category">
          <option>photo</option><option>document</option>
          <option>screenshot</option><option>other</option>
        </select>
      </label>
      <label>Description <textarea v-model="form.description" rows="3" required></textarea></label>
      <button type="submit">Add</button>
    </form>
    <p v-if="msg" class="ok">{{ msg }}</p>
  </details>
</template>

<style scoped>
.page-head { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 1.2rem; }
.page-head h1 { margin: 0; font-size: 1.9rem; }
.sub { margin: .25rem 0 0; color: var(--muted); }
.count {
  background: #eff6ff; color: var(--primary); font-weight: 600; font-size: .85rem;
  padding: .3rem .8rem; border-radius: 999px;
}
.search { margin-bottom: 1rem; }
.muted { color: var(--muted); }

.empty { text-align: center; padding: 3rem 1rem; color: var(--muted); }
.empty svg { color: #94a3b8; }
.empty h3 { margin: .8rem 0 .2rem; color: var(--text); }
.empty p { margin: 0; }

.list { display: flex; flex-direction: column; gap: .9rem; }
.item {
  display: flex; gap: 1rem; align-items: flex-start; background: #fff;
  border: 1px solid var(--border); border-radius: var(--radius); padding: 1rem 1.1rem;
  box-shadow: var(--shadow);
}
.thumb {
  flex: none; width: 64px; height: 64px; border-radius: 12px; display: grid; place-items: center;
  background: #eff6ff; color: var(--primary);
}
.body { flex: 1; min-width: 0; }
.top { display: flex; align-items: center; gap: .6rem; flex-wrap: wrap; }
.top h3 { margin: 0; font-size: 1.05rem; }
.tag {
  font-size: .7rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em;
  background: #f1f5f9; color: #475569; padding: .15rem .55rem; border-radius: 999px;
}
.text {
  margin: .4rem 0; color: #334155;
  display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;
}
.actions { display: flex; flex-direction: column; gap: .5rem; }
.actions button { padding: .4rem .9rem; font-size: .85rem; }

.quick { margin-top: 2rem; }
.quick summary { cursor: pointer; font-weight: 600; color: var(--muted); }
@media (max-width: 640px) {
  .item { flex-wrap: wrap; }
  .actions { flex-direction: row; width: 100%; }
}
</style>