import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api'

export const usePracticeStore = defineStore('practice', () => {
  const currentSession = ref(null)
  const words = ref([])
  const currentIndex = ref(0)
  const settings = ref({
    speed: 1.0,
    repeatCount: 1,
    autoPlay: true,
    showTranslation: false
  })

  async function startSession(wordbookId, mode) {
    const res = await api.post('/api/practice/session/start', {
      wordbook_id: wordbookId,
      mode: mode
    })
    currentSession.value = res.data
    return res.data
  }

  async function endSession() {
    if (!currentSession.value) return
    const res = await api.post(`/api/practice/session/${currentSession.value.id}/end`)
    const result = res.data
    currentSession.value = null
    return result
  }

  async function fetchWords(wordbookId, count = 20, mode = 'listen') {
    const params = { count, mode, speed: settings.value.speed }
    if (wordbookId) params.wordbook_id = wordbookId
    
    const res = await api.get('/api/practice/words', { params })
    words.value = res.data
    currentIndex.value = 0
    return res.data
  }

  async function submitAnswer(wordId, answer, mode) {
    if (!currentSession.value) return
    const res = await api.post('/api/practice/submit', null, {
      params: {
        session_id: currentSession.value.id,
        word_id: wordId,
        user_answer: answer,
        mode: mode
      }
    })
    return res.data
  }

  function nextWord() {
    if (currentIndex.value < words.value.length - 1) {
      currentIndex.value++
      return words.value[currentIndex.value]
    }
    return null
  }

  function prevWord() {
    if (currentIndex.value > 0) {
      currentIndex.value--
      return words.value[currentIndex.value]
    }
    return null
  }

  return {
    currentSession, words, currentIndex, settings,
    startSession, endSession, fetchWords, submitAnswer, nextWord, prevWord
  }
})
