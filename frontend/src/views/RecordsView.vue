<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const records = ref([])
const form = ref({ title: '', category: 'photo', description: '', contact_phone: '' })
const error = ref('')
const msg = ref('')

async function load() {
  try {
    records.value = (await api('/records')).data
  } catch (e) {
    error.value = e.message
  }
}

async function submit() {
  error.value = ''
  msg.value = ''
  try {
    await api('/records', {
      method: 'POST',
      body: { ...form.value, contact_phone: form.value.contact_phone || null },
    })
    msg.value = 'Record saved.'
    form.value = { title: '', category: 'photo', description: '', contact_phone: '' }
    await load()
  } catch (e) {
    error.value = e.message
  }
}

async function remove(id) {
  if (!confirm('Delete this record?')) return
  try {
    await api(`/records/${id}`, { method: 'DELETE' })
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div class="card">
    <h2>New record</h2>
    <form @submit.prevent="submit">
      <label>Title <input v-model="form.title" required maxlength="200" /></label>
      <label>Category
        <select v-model="form.category">
          <option>photo</option>
          <option>document</option>
          <option>screenshot</option>
          <option>other</option>
        </select>
      </label>
      <label>Description <textarea v-model="form.description" rows="3" required></textarea></label>
      <label>Contact phone (optional, stored encrypted) <input v-model="form.contact_phone" placeholder="+923001234567" /></label>
      <button type="submit">Save</button>
    </form>
    <p v-if="msg" class="ok">{{ msg }}</p>
    <p v-if="error" class="error">{{ error }}</p>
  </div>

  <h2>Your records ({{ records.length }})</h2>
  <div v-for="r in records" :key="r.id" class="card record">
    <b>{{ r.title }}</b> <small>[{{ r.category }}]</small>
    <p>{{ r.description }}</p>
    <p v-if="r.contact_phone"><small>Phone: {{ r.contact_phone }}</small></p>
    <small>{{ new Date(r.created_at).toLocaleString() }}</small>
    <button @click="remove(r.id)">Delete</button>
  </div>
  <p v-if="!records.length">No records yet.</p>
</template>
