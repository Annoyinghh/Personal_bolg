<template>
  <div class="page-container">
    <div class="card">
      <h2 class="card-title">选择题模式</h2>
      
      <div class="settings-area" v-if="!practicing">
        <el-form :inline="true">
          <el-form-item label="选择词库">
            <el-select v-model="selectedBook" placeholder="选择词库" clearable>
              <el-option v-for="book in wordbooks" :key="book.id" :label="book.name" :value="book.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="题目数量">
            <el-input-number v-model="wordCount" :min="5" :max="50" />
          </el-form-item>
        </el-form>
        <el-button type="primary" size="large" @click="startPractice">开始答题</el-button>
      </div>
      
      <div class="practice-area" v-else>
        <el-progress :percentage="progress" :stroke-width="10" class="progress-bar" />
        
        <div class="practice-card">
          <div class="question-number">第 {{ currentIndex + 1 }} 题</div>
          
          <div class="audio-area">
            <el-button circle size="large" type="primary" @click="playAudio" :loading="playing">
              <el-icon><VideoPlay /></el-icon>
            </el-button>
            <p>听音频，选择正确的翻译</p>
          </div>
          
          <div class="options-area">
            <div
              v-for="(option, index) in currentWord?.options"
              :key="index"
              :class="['option-item', getOptionClass(index)]"
              @click="selectOption(index)"
            >
              <span class="option-letter">{{ ['A', 'B', 'C', 'D'][index] }}</span>
              <span class="option-text">{{ option }}</span>
            </div>
          </div>
          
          <div v-if="answered" class="answer-feedback">
            <p v-if="isCorrect" class="correct">✓ 回答正确！</p>
            <p v-else class="wrong">
              ✗ 正确答案是：{{ currentWord?.translation }}
            </p>
            <p class="word-info">单词：{{ currentWord?.word }}</p>
          </div>
          
          <div class="action-buttons" v-if="answered">
            <el-button type="primary" @click="nextQuestion" v-if="currentIndex < words.length - 1">
              下一题
            </el-button>
            <el-button type="success" @click="finishPractice" v-else>
              完成答题
            </el-button>
          </div>
        </div>
        
        <div class="score-display">
          正确：<span class="correct">{{ correctCount }}</span> / 
          错误：<span class="wrong">{{ wrongCount }}</span>
        </div>
      </div>
    </div>
    
    <el-dialog v-model="showResult" title="答题完成" width="500px">
      <div class="result-content">
        <div class="result-icon">{{ accuracy >= 80 ? '🏆' : accuracy >= 60 ? '👍' : '💪' }}</div>
        <h3>{{ accuracy >= 80 ? '太棒了！' : accuracy >= 60 ? '继续加油！' : '需要多练习哦！' }}</h3>
        <div class="result-stats">
          <div class="stat-row">
            <span>总题数</span>
            <span>{{ words.length }}</span>
          </div>
          <div class="stat-row">
            <span>正确</span>
            <span class="correct">{{ correctCount }}</span>
          </div>
          <div class="stat-row">
            <span>错误</span>
            <span class="wrong">{{ wrongCount }}</span>
          </div>
          <div class="stat-row highlight">
            <span>正确率</span>
            <span>{{ accuracy.toFixed(1) }}%</span>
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
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const wordbooks = ref([])
const selectedBook = ref(null)
const wordCount = ref(20)

const practicing = ref(false)
const words = ref([])
const currentIndex = ref(0)
const selectedOption = ref(null)
const answered = ref(false)
const isCorrect = ref(false)
const playing = ref(false)
const showResult = ref(false)

const sessionId = ref(null)
const correctCount = ref(0)
const wrongCount = ref(0)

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
      mode: 'choice'
    })
    sessionId.value = sessionRes.data.id
    
    const params = { count: wordCount.value, mode: 'choice' }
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
    selectedOption.value = null
    answered.value = false
    
    setTimeout(() => playAudio(), 500)
  } catch (e) {
    console.error(e)
  }
}

function playAudio() {
  if (!currentWord.value) return
  
  playing.value = true
  const utterance = new SpeechSynthesisUtterance(currentWord.value.word)
  utterance.onend = () => {
    playing.value = false
  }
  speechSynthesis.speak(utterance)
}

function getOptionClass(index) {
  if (!answered.value) {
    return selectedOption.value === index ? 'selected' : ''
  }
  
  if (index === currentWord.value.correct_index) {
    return 'correct'
  }
  
  if (selectedOption.value === index && !isCorrect.value) {
    return 'wrong'
  }
  
  return ''
}

async function selectOption(index) {
  if (answered.value) return
  
  selectedOption.value = index
  answered.value = true
  isCorrect.value = index === currentWord.value.correct_index
  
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
        user_answer: currentWord.value.options[index],
        mode: 'choice'
      }
    })
  } catch (e) {
    console.error(e)
  }
}

function nextQuestion() {
  currentIndex.value++
  selectedOption.value = null
  answered.value = false
  
  setTimeout(() => playAudio(), 300)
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

.question-number {
  font-size: 14px;
  color: #999;
  margin-bottom: 20px;
}

.audio-area {
  margin-bottom: 30px;
  
  p {
    margin-top: 12px;
    color: #666;
  }
}

.options-area {
  max-width: 500px;
  margin: 0 auto;
}

.option-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  margin-bottom: 12px;
  border: 2px solid #dcdfe6;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  
  &:hover:not(.correct):not(.wrong) {
    border-color: var(--primary-color);
    background: rgba(64, 158, 255, 0.05);
  }
  
  &.selected {
    border-color: var(--primary-color);
    background: rgba(64, 158, 255, 0.1);
  }
  
  &.correct {
    border-color: var(--success-color);
    background: rgba(103, 194, 58, 0.1);
  }
  
  &.wrong {
    border-color: var(--danger-color);
    background: rgba(245, 108, 108, 0.1);
  }
  
  .option-letter {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: #f5f7fa;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    margin-right: 16px;
  }
  
  .option-text {
    flex: 1;
    text-align: left;
  }
}

.answer-feedback {
  margin: 20px 0;
  padding: 16px;
  border-radius: 8px;
  
  .correct {
    color: var(--success-color);
    font-size: 18px;
    font-weight: bold;
  }
  
  .wrong {
    color: var(--danger-color);
    font-size: 18px;
    font-weight: bold;
  }
  
  .word-info {
    margin-top: 8px;
    color: #666;
  }
}

.score-display {
  margin-top: 20px;
  font-size: 16px;
  
  .correct { color: var(--success-color); font-weight: bold; }
  .wrong { color: var(--danger-color); font-weight: bold; }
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
      
      &.highlight {
        background: #f5f7fa;
        font-weight: bold;
      }
      
      .correct { color: var(--success-color); }
      .wrong { color: var(--danger-color); }
    }
  }
}
</style>
