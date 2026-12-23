<script setup>
import { auth } from '../auth'
</script>

<template>
  <section class="hero">
    <span class="pill">AI-powered · Accessible · Private</span>
    <h1>See the world<br />through words.</h1>
    <p class="lead">
      Upload any picture and our AI describes it in clear language, then reads it out loud.
      Built for accessibility and protected by modern web security.
    </p>
    <div class="cta">
      <template v-if="auth.user">
        <RouterLink to="/describe" class="btn btn-primary btn-lg">Describe an image</RouterLink>
        <RouterLink to="/history" class="btn btn-lg ghost">My history</RouterLink>
      </template>
      <template v-else>
        <RouterLink to="/register" class="btn btn-primary btn-lg">Create free account</RouterLink>
        <RouterLink to="/login" class="btn btn-lg ghost">Login</RouterLink>
      </template>
    </div>
  </section>

  <section class="features">
    <article class="feature">
      <div class="icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" />
          <path d="M21 15l-5-5L5 21" />
        </svg>
      </div>
      <h3>Describe any image</h3>
      <p>Upload a photo, ask a question about it and get a clear written description in seconds.</p>
    </article>
    <article class="feature">
      <div class="icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M11 5L6 9H2v6h4l5 4V5z" /><path d="M15.5 8.5a5 5 0 010 7M19 5a10 10 0 010 14" />
        </svg>
      </div>
      <h3>Hear it spoken</h3>
      <p>Every description can be read aloud, so people who cannot see the screen are not left out.</p>
    </article>
    <article class="feature">
      <div class="icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5l8-3z" /><path d="M9 12l2 2 4-4" />
        </svg>
      </div>
      <h3>Secure by design</h3>
      <p>Hashed passwords, signed login cookies, role-based access and encrypted personal data.</p>
    </article>
  </section>

  <section class="steps">
    <h2>How it works</h2>
    <div class="step-row">
      <div class="step"><span class="num">1</span><h4>Upload</h4><p>Add a picture from your device.</p></div>
      <div class="step"><span class="num">2</span><h4>Ask</h4><p>Type what you want to know about it.</p></div>
      <div class="step"><span class="num">3</span><h4>Listen or read</h4><p>Get the answer as text and as speech.</p></div>
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative; overflow: hidden; text-align: center; color: #fff;
  padding: 4.5rem 1.5rem; border-radius: 24px;
  background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #2563eb 100%);
  box-shadow: 0 20px 50px rgba(30, 58, 138, .25);
}
.hero::before {
  content: ""; position: absolute; inset: -40% -10% auto auto; width: 420px; height: 420px;
  background: radial-gradient(circle, rgba(96, 165, 250, .45), transparent 65%);
}
.hero > * { position: relative; }
.pill {
  display: inline-block; padding: .35rem .9rem; border-radius: 999px; font-size: .8rem; font-weight: 600;
  background: rgba(255, 255, 255, .12); border: 1px solid rgba(255, 255, 255, .25);
}
.hero h1 { font-size: clamp(2.2rem, 5vw, 3.6rem); margin: 1.2rem 0 1rem; }
.lead { max-width: 620px; margin: 0 auto 2rem; color: #dbeafe; font-size: 1.1rem; }
.cta { display: flex; gap: .8rem; justify-content: center; flex-wrap: wrap; }
.ghost { background: rgba(255, 255, 255, .1); border-color: rgba(255, 255, 255, .35); color: #fff; }
.ghost:hover { background: rgba(255, 255, 255, .2); }

.features { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1.25rem; margin-top: 2.5rem; }
.feature {
  background: #fff; border: 1px solid var(--border); border-radius: var(--radius);
  padding: 1.5rem; box-shadow: var(--shadow); transition: transform .15s, box-shadow .15s;
}
.feature:hover { transform: translateY(-3px); box-shadow: 0 14px 34px rgba(15, 23, 42, .1); }
.icon {
  width: 46px; height: 46px; border-radius: 12px; display: grid; place-items: center;
  background: #eff6ff; color: var(--primary); margin-bottom: 1rem;
}
.icon svg { width: 24px; height: 24px; }
.feature h3 { margin: 0 0 .4rem; }
.feature p { margin: 0; color: var(--muted); font-size: .95rem; }

.steps { margin-top: 3rem; text-align: center; }
.step-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1.25rem; margin-top: 1.5rem; }
.step { padding: 1rem; }
.num {
  display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%;
  background: var(--primary); color: #fff; font-weight: 700; margin-bottom: .6rem;
}
.step h4 { margin: 0 0 .25rem; font-size: 1.05rem; }
.step p { margin: 0; color: var(--muted); font-size: .92rem; }
</style>
