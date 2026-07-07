import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.message)
    return Promise.reject(error)
  },
)

export default apiClient

// ── 术式相关 ──

export function listProcedures() {
  return apiClient.get('/procedures')
}

export function getProcedure(code: string) {
  return apiClient.get(`/procedures/${code}`)
}

export function getProcedureSteps(code: string) {
  return apiClient.get(`/procedures/${code}/steps`)
}

// ── 视频上传 ──

export function uploadVideo(formData: FormData) {
  return apiClient.post('/videos/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// ── 审核 ──

export function listPendingReviews() {
  return apiClient.get('/reviews/pending')
}

export function adjustSegment(segmentId: number, data: { new_start?: number; new_end?: number }) {
  return apiClient.put(`/reviews/segments/${segmentId}`, data)
}

// ── 用户查询 ──

export function submitQuery(queryText: string, userId?: number) {
  return apiClient.post('/query', { query_text: queryText, user_id: userId })
}

// ── 反馈 ──

export function submitFeedback(data: { user_id: number; query_id: number; overall_rating: number; comment?: string }) {
  return apiClient.post('/feedback', data)
}
