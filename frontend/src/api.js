
const BACKEND_URL = import.meta.env.VITE_API_BASE_URL || ''
const API_BASE = `${BACKEND_URL.replace(/\/$/, '')}/api`

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options)
  const contentType = res.headers.get('content-type') || ''
  const data = contentType.includes('application/json')
    ? await res.json()
    : await res.text()

  if (!res.ok) {
    const message =
      typeof data === 'object' && data?.detail
        ? data.detail
        : 'Request failed'

    throw new Error(message)
  }

  return data
}

export const api = {
  getDomains: () => request('/domains'),

  screenResume: (domain, file) => {
    const formData = new FormData()
    formData.append('domain', domain)
    formData.append('file', file)

    return request('/attempts/screen-resume', {
      method: 'POST',
      body: formData,
    })
  },

  getAttempt: (attemptId) => request(`/attempts/${attemptId}`),

  startAptitude: (attemptId) =>
    request(`/attempts/${attemptId}/aptitude/start`, {
      method: 'POST',
    }),

  submitAptitude: (attemptId, answers) =>
    request(`/attempts/${attemptId}/aptitude/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers }),
    }),

  startCoding: (attemptId) =>
    request(`/attempts/${attemptId}/coding/start`, {
      method: 'POST',
    }),

  runCodingSample: (attemptId, payload) =>
    request(`/attempts/${attemptId}/coding/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  submitCoding: (attemptId, submissions) =>
    request(`/attempts/${attemptId}/coding/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ submissions }),
    }),

  startHr: (attemptId) =>
    request(`/attempts/${attemptId}/hr/start`, {
      method: 'POST',
    }),

  submitHrAnswer: (attemptId, answer) =>
    request(`/attempts/${attemptId}/hr/answer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answer }),
    }),

  logViolation: (attemptId, violationType, stage, details = '') =>
    request(`/attempts/${attemptId}/violation`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        violation_type: violationType,
        stage,
        details,
      }),
    }),

  terminateAttempt: (attemptId, reason) =>
    request(`/attempts/${attemptId}/terminate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason }),
    }),

  getAdminDashboard: () => request('/admin/dashboard'),

  authorizeResume: (attemptId) =>
    request(`/admin/attempts/${attemptId}/authorize-resume`, {
      method: 'POST',
    }),

  getExportUrl: (format = 'csv') =>
    `${API_BASE}/admin/export?format=${format}`,
}
