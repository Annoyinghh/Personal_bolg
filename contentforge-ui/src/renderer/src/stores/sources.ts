import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../composables/useBridge'
import type { Source, Extraction, GeneratedContent } from '../types'

export const useSourcesStore = defineStore('sources', () => {
  const sources = ref<Source[]>([])
  const currentSource = ref<Source | null>(null)
  const currentContents = ref<GeneratedContent[]>([])
  const currentExtraction = ref<Extraction | null>(null)
  const loading = ref(false)

  async function fetchSources() {
    loading.value = true
    try {
      const res = await api.get('/api/sources')
      sources.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function fetchSourceById(id: string) {
    loading.value = true
    try {
      const [sourceRes, contentsRes, extractionRes] = await Promise.all([
        api.get(`/api/sources/${id}`),
        api.get(`/api/sources/${id}/contents`),
        api.get(`/api/sources/${id}/extraction`),
      ])
      currentSource.value = sourceRes.data
      currentContents.value = contentsRes.data
      currentExtraction.value = extractionRes.data
    } finally {
      loading.value = false
    }
  }

  async function deleteSource(id: string) {
    await api.delete(`/api/sources/${id}`)
    sources.value = sources.value.filter((s) => s.id !== id)
  }

  async function searchSources(query: string) {
    const res = await api.get('/api/search', { params: { q: query } })
    sources.value = res.data
  }

  return {
    sources,
    currentSource,
    currentContents,
    currentExtraction,
    loading,
    fetchSources,
    fetchSourceById,
    deleteSource,
    searchSources,
  }
})
