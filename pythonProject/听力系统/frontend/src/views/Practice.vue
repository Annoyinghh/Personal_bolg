<template>
  <div class="page-container">
    <div class="card">
      <h2 class="card-title">听力练习</h2>
      
      <!-- 设置区域 -->
      <div class="settings-area" v-if="!practicing">
        <el-form :inline="true">
          <el-form-item label="选择词库">
            <el-select v-model="selectedBook" placeholder="选择词库" clearable>
              <el-option v-for="book in wordbooks" :key="book.id" :label="book.name" :value="book.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="单词数量">
            <el-input-number v-model="wordCount" :min="5" :max="100" />
          </el-form-item>
          <el-form-item label="播放速度">
            <el-slider v-model="speed" :min="0.5" :max="2" :step="0.1" :format-tooltip="v => v + 'x'" style="width: 150px" />
          </el-form-item>
          <el-form-item label="重复次数">
            <el-input-number v-model="repeatCount" :min="1" :max="5" />
          </el-form-item>
        </el-form>
        <el-button type="primary" size="large" @click="startPractice">开始练习</el-button>
      </div>
      
      <!-- 练习区域 -->
      <div class="practice-area" v-else>
        <el-progress :percentage="progress" :stroke-width="10" class="progress-bar" />
        
        <div class="practice-card">
          <div class="word-display">{{ currentWord?.word }}</div>
          <div class="phonetic-display" v-if="currentWord?.phonetic">[{{ currentWord.phonetic }}]</div>
          <div class="translation-display" v-if="showTranslation">{{ currentWord?.translation }}</div>
          
          <div class="audio-controls">
            <el-button circle size="large" @click="playAudio" :loading="playing">
              <el-icon><VideoPlay /></el-icon>
            </el-button>
            <el-button circle @click="toggleTranslation">
              <el-icon><View /></el-icon>
            </el-button>
          </div>
          
          <div class="example-sentence" v-if="currentWord?.example_sentence">
            <p>{{ currentWord.example_sentence }}</p>
            <p class="translation">{{ currentWord.example_translation }}</p>
          </div>
        </div>
        
        <div class="navigation">
          <el-button @click="prevWord" :disabled="currentIndex === 0">
            <el-icon><ArrowLeft /></el-icon> 上一个
          </el-button>
          <span class="word-counter">{{ currentIndex + 1 }} / {{ words.length }}</span>
          <el-button type="primary" @click="nextWord" v-if="currentIndex < words.length - 1">
            下一个 <el-icon><ArrowRight /></el-icon>
          </el-button>
          <el-button type="success" @click="finishPractice" v-else>
            完成练习
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 结果弹窗 -->
    <el-dialog v-model="showResult" title="练习完成" width="400px">
      <div class="result-content">
        <div class="result-icon">🎉</div>
        <h3>恭喜完成练习！</h3>
        <div class="result-stats">
          <p>学习单词：{{ words.length }} 个</p>
          <p>学习时长：{{ formatDuration(duration) }}</p>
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
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { Howl } from 'howler'
import api from '../api'
import { ElMessage } from 'element-plus'

const wordbooks = ref([])
const selectedBook = ref(null)
const wordCount = ref(20)
const speed = ref(1.0)
const repeatCount = ref(1)

const practicing = ref(false)
const words = ref([])
const currentIndex = ref(0)
const showTranslation = ref(false)
const playing = ref(false)
const showResult = ref(false)

const sessionId = ref(null)
const startTime = ref(null)
const duration = ref(0)

let sound = null
let timer = null

const currentWord = computed(() => words.value[currentIndex.value])
const progress = computed(() => ((currentIndex.value + 1) / words.value.length) * 100)

onMounted(async () => {
  try {
    const res = await api.get('/api/words/books')
    wordbooks.value = res.data
  } catch (e) {
    console.error(e)
  }
})

onUnmounted(() => {
  if (sound) sound.unload()
  if (timer) clearInterval(timer)
})

async function startPractice() {
  try {
    // 开始会话
    const sessionRes = await api.post('/api/practice/session/start', {
      wordbook_id: selectedBook.value,
      mode: 'listen'
    })
    sessionId.value = sessionRes.data.id
    
    // 获取单词
    const params = { count: wordCount.value, mode: 'listen', speed: speed.value }
    if (selectedBook.value) params.wordbook_id = selectedBook.value
    
    const wordsRes = await api.get('/api/practice/words', { params })
    words.value = wordsRes.data
    
    if (words.value.length === 0) {
      ElMessage.warning('没有可练习的单词')
      return
    }
    
    practicing.value = true
    currentIndex.value = 0
    showTranslation.value = false
    startTime.value = Date.now()
    
    // 开始计时
    timer = setInterval(() => {
      duration.value = Math.floor((Date.now() - startTime.value) / 1000)
    }, 1000)
    
    // 自动播放第一个
    setTimeout(() => playAudio(), 500)
  } catch (e) {
    console.error(e)
  }
}

function playAudio() {
  if (!currentWord.value) return
  
  playing.value = true
  
  // 使用 Web Speech API 作为备选
  if (!currentWord.value.audio_url) {
    const utterance = new SpeechSynthesisUtterance(currentWord.value.word)
    utterance.rate = speed.value
    utterance.onend = () => {
      playing.value = false
    }
    speechSynthesis.speak(utterance)
    return
  }
  
  if (sound) sound.unload()
  
  sound = new Howl({
    src: [currentWord.value.audio_url],
    rate: speed.value,
    onend: () => {
      playing.value = false
    },
    onloaderror: () => {
      // 回退到 Web Speech API
      const utterance = new SpeechSynthesisUtterance(currentWord.value.word)
      utterance.rate = speed.value
      utterance.onend = () => {
        playing.value = false
      }
      speechSynthesis.speak(utterance)
    }
  })
  
  sound.play()
}

function toggleTranslation() {
  showTranslation.value = !showTranslation.value
}

function prevWord() {
  if (currentIndex.value > 0) {
    currentIndex.value--
    showTranslation.value = false
    playAudio()
  }
}

function nextWord() {
  if (currentIndex.value < words.value.length - 1) {
    currentIndex.value++
    showTranslation.value = false
    playAudio()
  }
}

async function finishPractice() {
  if (timer) clearInterval(timer)
  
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
  currentIndex.value = 0
  duration.value = 0
}

function formatDuration(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}分${secs}秒`
}
</script>

<style scoped lang="scss">
.settings-area {
  margin-bottom: 20px;
  
  .el-form {
    margin-bottom: 20px;
  }
}

.practice-area {
  text-align: center;
}

.navigation {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 30px;
  
  .word-counter {
    font-size: 16px;
    color: #666;
  }
}

.example-sentence {
  margin-top: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  text-align: left;
  
  .translation {
    color: #666;
    font-size: 14px;
    margin-top: 8px;
  }
}

.result-content {
  text-align: center;
  
  .result-icon {
    font-size: 64px;
    margin-bottom: 16px;
  }
  
  h3 {
    margin-bottom: 20px;
  }
  
  .result-stats {
    color: #666;
    
    p {
      margin: 8px 0;
    }
  }
}
</style>
