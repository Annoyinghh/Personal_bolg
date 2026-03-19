import { defineStore } from 'pinia'
import api from '@/api'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user')) || null)

  const isAuthenticated = computed(() => !!token.value)

  function setToken(newToken) {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  function setUser(newUser) {
    user.value = newUser
    localStorage.setItem('user', JSON.stringify(newUser))
  }

  function clearAuth() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  const logout = clearAuth

  async function login(username, password) {
    try {
      const response = await api.post('/api/auth/login', { username, password })
      const { token: newToken, user: newUser } = response.data
      setToken(newToken)
      setUser(newUser)
      return true
    } catch (error) {
      console.error('登录失败:', error)
      return false
    }
  }

  async function register(username, password, email) {
    try {
      const response = await api.post('/api/auth/register', { username, password, email })
      const { token: newToken, user: newUser } = response.data
      setToken(newToken)
      setUser(newUser)
      return true
    } catch (error) {
      console.error('注册失败:', error)
      return false
    }
  }

  async function getUserInfo() {
    try {
      const response = await api.get('/api/auth/me')
      setUser(response.data)
      return response.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      throw error
    }
  }

  return {
    token,
    user,
    isAuthenticated,
    setToken,
    setUser,
    clearAuth,
    logout,
    login,
    register,
    getUserInfo
  }
}) 