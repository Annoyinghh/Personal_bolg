import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const api = axios.create({
  baseURL: 'http://localhost:8080',
  timeout: 5000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response) {
      const status = error.response.status
      const message = error.response.data?.message
      if (status === 401) {
        // 未授权，清除token并跳转到登录页
        const authStore = useAuthStore()
        authStore.logout()
        window.location.href = '/login'
      }
      // 其余错误由调用方通过 error.response 自行处理，不在此统一弹窗
    }
    return Promise.reject(error)
  }
)

export default api 