export async function api(path, { method = 'GET', body } = {}) {
  const isForm = body instanceof FormData
  const res = await fetch(`/api/v1${path}`, {
    method,
    headers: body && !isForm ? { 'Content-Type': 'application/json' } : {},
    body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
  })
  let data = null
  try { data = await res.json() } catch { /* body khali ho sakti hai */ }
  if (!res.ok) {
    const msg =
      res.status === 429
        ? 'Too many attempts. Please wait a minute and try again.'
        : data?.error?.message || `Request failed (${res.status})`
    const err = new Error(msg)
    err.status = res.status
    throw err
  }
  return data
}
