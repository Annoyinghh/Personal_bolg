<template>
  <div class="page-container">
    <div class="card">
      <h2 class="card-title">听写模式</h2>
      
      <!-- 设置区域 -->
      <div class="settings-area" v-if="!practicing">
        <el-form :inline="true">
          <el-form-item label="选择词库">
            <el-select v-model="selectedBook" placeholder="选择词库" clearable>
              <el-option v-for="book in wordbooks" :key="book.id" :label="book.name" :value="book.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="单词数量">
            <el-input-number v-model="wordCount" :min="5" :max="50" />
          </el-form-item>
          <el-form-item label="播放速度">
            <el-slider v-model="speed" :min="0.5" :max="2" :step="0.1" style="width: 150px" />
          </el-form-item>
        </el-form>
        <el-button type="primary" size="large" @click="startPractice">开始听写</el-button>
      </div>
      
      <!-- 练习区域 -->
      <div class="practice-area" v-else>
        <el-progress :percentage="progress" :stroke-width="10" class="progress-bar" />
        
        <div class="practice-card">
          <div class="audio-controls">
            <el-button circle size="large" type="primary" @click="playAudio" :loading="playing">
              <el-icon><VideoPlay /></el-icon>
            </el-button>
            <span class="hint">点击播放音频，然后输入你听到的单词</span>
          </div>
          
          <div class="input-area">
            <el-input
              v-model="userInput"
              placeholder="输入你听到的单词"
              size="large"
              @keyup.enter="submitAnswer"
              :disabled="answered"
              ref="inputRef"
            />
          </div>
          
          <!-- 答案反馈 -->
          <div v-if="answered" :class="['result-feedback', isCorrect ? 'correct' : 'wrong']">
            <div class="feedback-icon">{{ isCorrect ? '✓' : '✗' }}</div>
            <div class="feedback-text">
              <p v-if="isCorrect">回答正确！</p>
              <p v-else>
                正确答案：<strong>{{ currentWord?.word }}</strong>
              </p>
              <p class="translation">{{ currentWord?.translation }}</p>
            </div>
          </div>
          
          <div class="action-buttons">
            <el-button v-if="!answered" type="primary" @click="submitAnswer" :disabled="!userInput">
              提交答案
            </el-button>
            <el-button v-else-if="currentIndex < words.length - 1" type="primary" @click="nextWord">
              下一个
            </el-button>
            <el-button v-else type="success" @click="finishPractice">
              完成练习
            </el-button>
          </div>
        </div>
        
        <div class="word-counter">{{ currentIndex + 1 }} / {{ words.length }}</div>
      </div>
    </div>
    
    <!-- 结果弹窗 -->
    <el-dialog v-model="showResult" title="听写完成" width="500px">
      <div class="result-content">
        <div class="result-icon">{{ accuracy >= 80 ? '🎉' : accuracy >= 60 ? '👍' : '💪' }}</div>
        <h3>练习完成！</h3>
        <div class="result-stats">
          <div class="stat-row">
            <span>正确</span>
            <span class="correct">{{ correctCount }}</span>
          </div>
          <div class="stat-row">
            <span>错误</span>
            <span class="wrong">{{ wrongCount }}</span>
          </div>
          <div class="stat-row">
            <span>正确率</span>
            <span :class="accuracy >= 80 ? 'correct' : accuracy >= 60 ? 'warning' : 'wrong'">
              {{ accuracy.toFixed(1) }}%
            </span>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="showResult = false">关闭</el-button>
        <el-button type="primary" @click="restartPractice">再来一次</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const wordbooks = ref([])
const selectedBook = ref(null)
const wordCount = ref(20)
const speed = ref(1.0)

const practicing = ref(false)
const words = ref([])
const currentIndex = ref(0)
const userInput = ref('')
const answered = ref(false)
const isCorrect = ref(false)
const playing = ref(false)
const showResult = ref(false)

const sessionId = ref(null)
const correctCount = ref(0)
const wrongCount = ref(0)
const inputRef = ref()

const currentWord = computed(() => words.value[currentIndex.value])
const progress = computed(() => ((currentIndex.value + 1) / words.value.length) * 100)
const accuracy = computed(() => {
  const total = correctCount.value + wrongCount.value
  return total > 0 ? (correctCount.value / total) * 100 : 0
})

onMounted(async () => {
  try {
    const res = await api.get('/api/words/books')
    wordbooks.value = res.data
  } catch (e) {
    console.error(e)
  }
})

async function startPractice() {
  try {
    const sessionRes = await api.post('/api/practice/session/start', {
      wordbook_id: selectedBook.value,
      mode: 'dictation'
    })
    sessionId.value = sessionRes.data.id
    
    const params = { count: wordCount.value, mode: 'dictation', speed: speed.value }
    if (selectedBook.value) params.wordbook_id = selectedBook.value
    
    const wordsRes = await api.get('/api/practice/words', { params })
    words.value = wordsRes.data
    
    if (words.value.length === 0) {
      ElMessage.warning('没有可练习的单词')
      return
    }
    
    practicing.value = true
    currentIndex.value = 0
    correctCount.value = 0
    wrongCount.value = 0
    userInput.value = ''
    answered.value = false
    
    setTimeout(() => {
      playAudio()
      inputRef.value?.focus()
    }, 500)
  } catch (e) {
    console.error(e)
  }
}

function playAudio() {
  if (!currentWord.value) return
  
  playing.value = true
  const utterance = new SpeechSynthesisUtterance(currentWord.value.word)
  utterance.rate = speed.value
  utterance.onend = () => {
    playing.value = false
  }
  speechSynthesis.speak(utterance)
}

async function submitAnswer() {
  if (!userInput.value.trim() || answered.value) return
  
  isCorrect.value = userInput.value.toLowerCase().trim() === currentWord.value.word.toLowerCase()
  answered.value = true
  
  if (isCorrect.value) {
    correctCount.value++
  } else {
    wrongCount.value++
  }
  
  try {
    await api.post('/api/practice/submit', null, {
      params: {
        session_id: sessionId.value,
        word_id: currentWord.value.id,
        user_answer: userInput.value,
        mode: 'dictation'
      }
    })
  } catch (e) {
    console.error(e)
  }
}

function nextWord() {
  currentIndex.value++
  userInput.value = ''
  answered.value = false
  
  nextTick(() => {
    playAudio()
    inputRef.value?.focus()
  })
}

async function finishPractice() {
  try {
    await api.post(`/api/practice/session/${sessionId.value}/end`)
  } catch (e) {
    console.error(e)
  }
  showResult.value = true
}

function restartPractice() {
  showResult.value = false
  practicing.value = false
  words.value = []
}
</script>

<style scoped lang="scss">
.settings-area {
  margin-bottom: 20px;
}

.practice-area {
  text-align: center;
}

.audio-controls {
  margin-bottom: 30px;
  
  .hint {
    display: block;
    margin-top: 12px;
    color: #999;
  }
}

.input-area {
  max-width: 400px;
  margin: 0 auto 20px;
  
  :deep(.el-input__inner) {
    text-align: center;
    font-size: 24px;
  }
}

.feedback-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.feedback-text {
  strong {
    color: var(--primary-color);
  }
  
  .translation {
    color: #666;
    margin-top: 8px;
  }
}

.action-buttons {
  margin-top: 20px;
}

.word-counter {
  margin-top: 20px;
  color: #999;
}

.result-content {
  text-align: center;
  
  .result-icon {
    font-size: 64px;
    margin-bottom: 16px;
  }
  
  .result-stats {
    margin-top: 20px;
    
    .stat-row {
      display: flex;
      justify-content: space-between;
      padding: 12px 40px;
      border-bottom: 1px solid #eee;
      
      .correct { color: var(--success-color); font-weight: bold; }
      .wrong { color: var(--danger-color); font-weight: bold; }
      .warning { color: var(--warning-color); font-weight: bold; }
    }
  }
}
</style>
