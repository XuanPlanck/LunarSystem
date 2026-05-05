import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 120000,
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const status = error?.response?.status
    const message = error?.response?.data?.message
    const isTimeout = error?.code === 'ECONNABORTED' || String(error?.message || '').includes('timeout')

    if (isTimeout) {
      ElMessage.error('请求等待超时：训练/评估属于长任务，请稍后查看状态或继续观察实时进度。')
    }

    if (status === 400) {
      ElMessage.error('系统出现错误，请稍后重试' + (message ? `: ${message}` : ''))
    }

    return Promise.reject(error)
  }
)

export const unwrap = (response) => {
  const payload = response?.data
  if (payload && typeof payload === 'object' && 'code' in payload && payload.code !== 200) {
    return payload
  }
  return payload?.data ?? payload
}

export default api

