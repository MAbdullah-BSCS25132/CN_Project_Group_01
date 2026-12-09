
export async function api(path, { method = 'GET', body } = {}) {
  const res = await fetch(`/api/v1${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })

  let data = null

  try {
    data = await res.json()
  } catch {
    // Response body may be empty
  }

  if (!res.ok) {
    const err = new Error(
      data?.error?.message || `Request failed (${res.status})`
    )
    err.status = res.status
    throw err
  }

  return data
}

