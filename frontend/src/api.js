const BASE = ''

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (res.status === 204) return null
  const body = await res.json()
  if (!res.ok) throw new Error(body.error || `HTTP ${res.status}`)
  return body
}

export const getMatches  = ()         => request('/api/matches')
export const createMatch = (data)     => request('/api/matches', { method: 'POST', body: JSON.stringify(data) })
export const updateMatch = (id, data) => request(`/api/matches/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteMatch = (id)       => request(`/api/matches/${id}`, { method: 'DELETE' })
