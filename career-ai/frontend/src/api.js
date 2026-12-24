import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api',
  timeout: 60000,
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error.response?.data?.detail
    let message = '请求失败，请检查后端服务是否已启动'
    if (typeof detail === 'string') message = detail
    else if (Array.isArray(detail) && detail.length) message = detail[0]?.msg || message
    else if (error.message?.includes('timeout')) message = '请求超时，请稍后重试'
    ElMessage.error(message)
    return Promise.reject(error)
  },
)

export const careerApi = {
  plan: (data) => api.post('/career/plan', data),
}

export const skillsApi = {
  analyze: (data) => api.post('/skills/analyze', data),
}

export const resumeApi = {
  generate: (data) => api.post('/resume/generate', data),
  save: (data) => api.post('/resume/save', data),
  read: (id) => api.get(`/resume/${id}`),
}

export const interviewApi = {
  start: (data) => api.post('/interview/start', data),
  answer: (data) => api.post('/interview/answer', data),
}

export const healthApi = {
  check: () => api.get('/health'),
}

export default api
