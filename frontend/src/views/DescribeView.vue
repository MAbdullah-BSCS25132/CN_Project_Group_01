<script setup>
import { ref, nextTick, onBeforeUnmount } from 'vue'
import { api } from '../api'

const messages = ref([])
const prompt = ref('')
const detail = ref('short')
const file = ref(null)
const preview = ref('')
const sending = ref(false)
const error = ref('')
const autoSpeak = ref(false)
const speakingId = ref(null)
const fileInput = ref(null)
const bottom = ref(null)
let nextId = 1

const MAX_BYTES = 8 * 1024 * 1024
const suggestions = [
  'Describe this image in detail.',
  'Read any text you can see in this image.',
  'What is the main object in this picture?',
]

function pickFile(e) {
  error.value = ''
  const f = e.target.files[0]
  if (!f) return
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(f.type)) {
    error.value = 'Please choose a JPEG, PNG or WEBP image.'
    e.target.value = ''
    return
  }
  if (f.size > MAX_BYTES) {
    error.value = 'Image is too large (max 8 MB).'
    e.target.value = ''
    return
  }
  clearFile()
  file.value = f
  preview.value = URL.createObjectURL(f)
}

async function shrink(f, max = 1024) {
  const bmp = await createImageBitmap(f)
  const scale = Math.min(1, max / Math.max(bmp.width, bmp.height))
  if (scale === 1 && f.size < 1_500_000) return f

  const canvas = document.createElement('canvas')
  canvas.width = Math.round(bmp.width * scale)
  canvas.height = Math.round(bmp.height * scale)
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#fff'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  ctx.drawImage(bmp, 0, 0, canvas.width, canvas.height)

  const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.88))
  if (!blob) throw new Error('Image compression failed')

  return new File([blob], f.name.replace(/\\.\\w+$/, '') + '.jpg', {
    type: 'image/jpeg',
  })
}

function clearFile() {
  if (preview.value) URL.revokeObjectURL(preview.value)
  file.value = null
  preview.value = ''
  if (fileInput.value) fileInput.value.value = ''
}

async function scrollDown() {
  await nextTick()
  bottom.value?.scrollIntoView({ behavior: 'smooth' })
}

function speak(m) {
  if (!('speechSynthesis' in window)) {
    error.value = 'Speech is not supported in this browser.'
    return
  }
  const synth = window.speechSynthesis
  if (speakingId.value === m.id) {
    synth.cancel()
    speakingId.value = null
    return
  }
  synth.cancel()
  const u = new SpeechSynthesisUtterance(m.text)
  u.onend = u.onerror = () => {
    if (speakingId.value === m.id) speakingId.value = null
  }
  speakingId.value = m.id
  synth.speak(u)
}

async function send() {
  if (sending.value) return
  const text = prompt.value.trim()
  if (!file.value) { error.value = 'Please add an image first.'; return }
  if (!text) { error.value = 'Please type what you want to know.'; return }
  error.value = ''

  const form = new FormData()
  form.append('image', await shrink(file.value))
  form.append('prompt', text)
  form.append('detail', detail.value)

  // preview ka URL ab message ka hissa hai, isliye revoke nahi karte
  messages.value.push({ id: nextId++, role: 'user', text, image: preview.value })
  messages.value.push({ id: nextId++, role: 'assistant', text: '', loading: true })
  const bot = messages.value[messages.value.length - 1] // reactive reference

  prompt.value = ''
  file.value = null
  preview.value = ''
  if (fileInput.value) fileInput.value.value = ''
  sending.value = true
  scrollDown()

  try {
    const res = await api('/describe', { method: 'POST', body: form })
    bot.text = res.data.description
  } catch (e) {
    bot.text = e.message
    bot.failed = true
  } finally {
    bot.loading = false
    sending.value = false
    scrollDown()
    if (autoSpeak.value && !bot.failed) speak(bot)
  }
}

onBeforeUnmount(() => {
  window.speechSynthesis?.cancel()
  if (preview.value) URL.revokeObjectURL(preview.value)
  messages.value.forEach((m) => m.image && URL.revokeObjectURL(m.image))
})
</script>

<template>
  <div class="chat">
    <div v-if="!messages.length" class="welcome">
      <div class="logo">
        <svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="currentColor"
             stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z" /><circle cx="12" cy="12" r="3" />
        </svg>
      </div>
      <h1>What should I look at?</h1>
      <p>Add a picture, ask a question about it, and I will describe it. You can also listen to the answer.</p>
      <div class="chips">
        <button v-for="s in suggestions" :key="s" class="chip" @click="prompt = s">{{ s }}</button>
      </div>
    </div>

    <div v-else class="messages">
      <div v-for="m in messages" :key="m.id" class="row" :class="m.role">
        <div class="bubble" :class="{ failed: m.failed }">
          <img v-if="m.image" :src="m.image" class="shot" alt="Uploaded image" />
          <div v-if="m.loading" class="dots"><span></span><span></span><span></span></div>
          <p v-else class="msg-text">{{ m.text }}</p>
          <button v-if="m.role === 'assistant' && !m.loading && !m.failed"
                  class="btn-secondary listen" @click="speak(m)">
            {{ speakingId === m.id ? 'Stop' : 'Listen' }}
          </button>
        </div>
      </div>
      <div ref="bottom"></div>
    </div>

    <form class="composer" @submit.prevent="send">
      <div v-if="preview" class="attached">
        <img :src="preview" alt="Selected image" />
        <span>{{ file?.name }}</span>
        <button type="button" class="x" @click="clearFile" aria-label="Remove image">×</button>
      </div>

      <div class="input-row">
        <input ref="fileInput" type="file" accept="image/jpeg,image/png,image/webp"
               style="display: none" @change="pickFile" />
        <button type="button" class="btn-secondary attach" @click="fileInput.click()"
                title="Add an image">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
               stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21.4 11l-9.2 9.2a6 6 0 01-8.5-8.5l9.2-9.2a4 4 0 015.7 5.7l-9.2 9.2a2 2 0 01-2.8-2.8l8.5-8.5" />
          </svg>
        </button>
        <textarea v-model="prompt" rows="2" maxlength="1000"
                  placeholder="Ask something about the image…"
                  @keydown.enter.exact.prevent="send"></textarea>
        <button type="submit" :disabled="sending">{{ sending ? '…' : 'Send' }}</button>
      </div>

      <div class="options">
        <select v-model="detail" class="detail" aria-label="Detail level">
          <option value="short">Short answer</option>
          <option value="detailed">Detailed answer</option>
        </select>
        <label class="opt"><input v-model="autoSpeak" type="checkbox" /> Read answers aloud</label>
        <RouterLink to="/history" class="hist">View history →</RouterLink>
      </div>
      <p v-if="error" class="error">{{ error }}</p>
    </form>
  </div>
</template>

<style scoped>
.chat { max-width: 820px; margin: 0 auto; display: flex; flex-direction: column; min-height: calc(100vh - 230px); }

.welcome { text-align: center; padding: 3rem 1rem 1.5rem; flex: 1; }
.logo {
  width: 68px; height: 68px; border-radius: 20px; display: grid; place-items: center; margin: 0 auto 1rem;
  background: linear-gradient(135deg, #2563eb, #7c3aed); color: #fff; box-shadow: var(--shadow);
}
.welcome h1 { margin: 0 0 .5rem; font-size: 2rem; }
.welcome p { color: var(--muted); margin: 0 auto 1.5rem; max-width: 480px; }
.chips { display: flex; flex-wrap: wrap; gap: .6rem; justify-content: center; }
.chip {
  background: #fff; color: var(--text); border: 1px solid var(--border); font-weight: 500;
  font-size: .88rem; padding: .5rem .9rem; border-radius: 999px;
}
.chip:hover { background: #eff6ff; border-color: #bfdbfe; }

.messages { flex: 1; display: flex; flex-direction: column; gap: 1rem; padding: 1rem 0 1.5rem; }
.row { display: flex; }
.row.user { justify-content: flex-end; }
.bubble {
  max-width: 82%; padding: .8rem 1rem; border-radius: 18px; box-shadow: var(--shadow);
  background: #fff; border: 1px solid var(--border);
}
.row.user .bubble { background: var(--primary); color: #fff; border-color: var(--primary); border-bottom-right-radius: 6px; }
.row.assistant .bubble { border-bottom-left-radius: 6px; }
.bubble.failed { background: #fef2f2; border-color: #fecaca; color: #991b1b; }
.shot { display: block; max-width: 280px; max-height: 240px; border-radius: 12px; margin-bottom: .6rem; object-fit: cover; }
.msg-text { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
.listen { margin-top: .6rem; padding: .3rem .8rem; font-size: .82rem; }

.dots { display: flex; gap: 5px; padding: .3rem 0; }
.dots span { width: 8px; height: 8px; border-radius: 50%; background: #94a3b8; animation: blink 1.2s infinite; }
.dots span:nth-child(2) { animation-delay: .2s; }
.dots span:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 0%, 80%, 100% { opacity: .25; } 40% { opacity: 1; } }

.composer {
  position: sticky; bottom: 1rem; background: #fff; border: 1px solid var(--border);
  border-radius: 20px; padding: .8rem; box-shadow: 0 10px 40px rgba(15, 23, 42, .14);
}
.attached {
  display: inline-flex; align-items: center; gap: .6rem; background: #f1f5f9; border-radius: 12px;
  padding: .35rem .5rem; margin-bottom: .6rem; font-size: .85rem;
}
.attached img { width: 40px; height: 40px; object-fit: cover; border-radius: 8px; }
.x { padding: 0 .5rem; background: transparent; color: var(--muted); font-size: 1.2rem; border: none; }
.x:hover { background: #e2e8f0; color: var(--text); }
.input-row { display: flex; gap: .6rem; align-items: flex-end; }
.input-row textarea { margin: 0; flex: 1; width: auto; min-width: 0; resize: none; }
.input-row button[type="submit"] { width: auto; margin-top: 0; padding: .65rem 1.3rem; }
.attach { padding: .65rem .75rem; }
.options { display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; margin-top: .6rem; font-size: .85rem; }
.detail { width: auto; margin: 0; padding: .35rem .6rem; font-size: .85rem; }
.opt { display: flex; align-items: center; gap: .4rem; margin: 0; font-weight: 500; color: var(--muted); }
.opt input { width: auto; margin: 0; display: inline-block; }
.hist { margin-left: auto; font-weight: 600; text-decoration: none; }
.composer .error { margin-top: .6rem; }
</style>
