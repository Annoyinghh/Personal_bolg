import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../composables/useBridge'
import type { Stats } from '../types'

export const useStatsStore = defineStore('stats', () => {
  const stats = ref<Stats>({ total_sources: 0, total_contents: 0, by_platform: {} })
  const loading = ref(false)

  async function fetchStats() {
    loading.value = true
    try {
      const res = await api.get('/api/stats')
      stats.value = res.data
    } finally {
      loading.value = false
    }
  }

  return { stats, loading, fetchStats }
})
