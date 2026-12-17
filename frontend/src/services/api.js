import axios from 'axios'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 90000,
})

const HEALTH_URL = API_BASE_URL.replace(/\/api\/v1\/?$/, '/health')

export function warmupBackend() {
  if (import.meta.env.MODE === 'test') return Promise.resolve()
  return axios.get(HEALTH_URL, { timeout: 80000 }).catch(() => {})
}

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('cc_access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('cc_access_token')
      localStorage.removeItem('cc_user')
    }
    return Promise.reject(error)
  }
)

export function getApiErrorMessage(err, fallback = 'Something went wrong. Please try again.') {
  if (err?.code === 'ECONNABORTED' || String(err?.message || '').toLowerCase().includes('timeout')) {
    return 'The server took too long to respond (Render free tier may be waking up). Please click Retry in a few seconds.'
  }
  const detail = err?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d) => d.msg || JSON.stringify(d)).join('; ')
  }
  return err?.message || fallback
}

export const authService = {
  register: (payload) => apiClient.post('/auth/register', payload).then((r) => r.data),
  login: (payload) => apiClient.post('/auth/login', payload).then((r) => r.data),
  me: () => apiClient.get('/auth/me').then((r) => r.data),
  updateConsent: (ai_processing_consent) =>
    apiClient.put('/auth/consent', { ai_processing_consent }).then((r) => r.data),
  changePassword: (payload) =>
    apiClient.post('/auth/change-password', payload).then((r) => r.data),
}

export const profileService = {
  getMetadata: () => apiClient.get('/profile/metadata').then((r) => r.data),
  get: () => apiClient.get('/profile').then((r) => r.data),
  update: (payload) => apiClient.put('/profile', payload).then((r) => r.data),
}

export const jobsService = {
  getSourcesStatus: () => apiClient.get('/jobs/sources-status').then((r) => r.data),
  list: (params) => apiClient.get('/jobs', { params }).then((r) => r.data),
  discover: (payload) =>
    apiClient.post('/jobs/discover', payload, { timeout: 120000 }).then((r) => r.data),
  recommended: (params) => apiClient.get('/jobs/recommended', { params }).then((r) => r.data),
  checkEligibility: (jobId, useAi = false) =>
    apiClient
      .post(`/jobs/${jobId}/eligibility`, null, { params: { use_ai: useAi }, timeout: 120000 })
      .then((r) => r.data),
}

export const companiesService = {
  recommendations: (params) =>
    apiClient.get('/companies/recommendations', { params }).then((r) => r.data),
}

export const resumesService = {
  upload: (file, aiConsent) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('ai_consent', String(Boolean(aiConsent)))
    return apiClient
      .post('/resumes/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data)
  },
  list: () => apiClient.get('/resumes').then((r) => r.data),
  getText: (resumeId) => apiClient.get(`/resumes/${resumeId}/text`).then((r) => r.data),
  delete: (resumeId) => apiClient.delete(`/resumes/${resumeId}`),
  listAnalyses: () => apiClient.get('/resumes/analyses').then((r) => r.data),
  analyzeGeneral: (payload) =>
    apiClient.post('/resumes/analyze', payload, { timeout: 120000 }).then((r) => r.data),
  analyzeShortlist: (payload) =>
    apiClient.post('/resumes/shortlist-analysis', payload, { timeout: 120000 }).then((r) => r.data),
  exportApproved: (payload) =>
    apiClient
      .post('/resumes/export-approved', payload, { responseType: 'blob' })
      .then((r) => r.data),
}

export const skillGapService = {
  analyze: (payload) =>
    apiClient.post('/skill-gap/analyze', payload, { timeout: 120000 }).then((r) => r.data),
  reports: () => apiClient.get('/skill-gap/reports').then((r) => r.data),
}

export const applicationsService = {
  listSaved: () => apiClient.get('/applications/saved').then((r) => r.data),
  saveJob: (payload) => apiClient.post('/applications/saved', payload).then((r) => r.data),
  removeSaved: (savedId) => apiClient.delete(`/applications/saved/${savedId}`),
  list: () => apiClient.get('/applications').then((r) => r.data),
  create: (payload) => apiClient.post('/applications', payload).then((r) => r.data),
  update: (id, payload) => apiClient.patch(`/applications/${id}`, payload).then((r) => r.data),
  delete: (id) => apiClient.delete(`/applications/${id}`),
  analytics: () => apiClient.get('/applications/analytics').then((r) => r.data),
}

export const advisorService = {
  history: (sessionId = 'default') =>
    apiClient.get('/advisor/history', { params: { session_id: sessionId } }).then((r) => r.data),
  clear: (sessionId = 'default') =>
    apiClient.delete('/advisor/history', { params: { session_id: sessionId } }),
  chat: (payload) =>
    apiClient.post('/advisor/chat', payload, { timeout: 120000 }).then((r) => r.data),
}

export const dashboardService = {
  getSummary: () => apiClient.get('/dashboard').then((r) => r.data),
}
