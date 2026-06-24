import axios from 'axios'

const bridgeUrl = window.contentForge?.bridgeUrl || 'http://127.0.0.1:21570'

const api = axios.create({
  baseURL: bridgeUrl,
  timeout: 120000,
  headers: { 'Content-Type': 'application/json' },
})

export default api
