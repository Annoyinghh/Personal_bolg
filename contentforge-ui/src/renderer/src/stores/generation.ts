import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../composables/useBridge'

export const useGenerationStore = defineStore('generation', () => {
  const loading = ref(false)
  const result = ref<any>(null)
  const error = ref<string | null>(null)

  async function generate(params: {
    title: string
    text: string
    platforms: string[]
    framework: string
    lead_gen_mode?: any
  }) {
    loading.value = true
    error.value = null
    try {
      const res = await api.post('/api/generate', params)
      result.value = res.data
      return result.value
    } catch (err: any) {
      error.value = err.response?.data?.detail || err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  async function exportWechat(contentId: string, outputPath: string) {
    await api.post('/api/export/wechat', { content_id: contentId, output_path: outputPath })
  }

  async function exportDouyin(contentId: string, outputPath: string) {
    await api.post('/api/export/douyin', { content_id: contentId, output_path: outputPath })
  }

  return { loading, result, error, generate, exportWechat, exportDouyin }
})
