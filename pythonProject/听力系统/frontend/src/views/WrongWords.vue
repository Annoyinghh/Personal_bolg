<template>
  <div class="page-container">
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">错题本</h2>
        <el-button type="primary" @click="startReview" :disabled="wrongWords.length === 0">
          <el-icon><Refresh /></el-icon> 开始复习
        </el-button>
      </div>
      
      <el-empty v-if="wrongWords.length === 0" description="太棒了，没有错题！" />
      
      <el-table v-else :data="wrongWords" stripe>
        <el-table-column prop="word" label="单词" width="150">
          <template #default="{ row }">
            <span class="word-text">{{ row.word }}</span>
            <el-button link @click="playWord(row.word)">
              <el-icon><VideoPlay /></el-icon>
            </el-button>
          </template>
        </el-table-column>
        <el-table-column prop="translation" label="翻译" width="200" />
        <el-table-column prop="user_input" label="你的答案" width="150">
          <template #default="{ row }">
            <span class="wrong-answer">{{ row.user_input }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="mode" label="模式" width="100">
          <template #default="{ row }">
            {{ getModeLabel(row.mode) }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-if="total > pageSize"
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="fetchWrongWords"
        style="margin-top: 20px; justify-content: center"
      />
    </div>
    
    <!-- 复习模式 -->
    <el-dialog v-model="showReview" title="错题复习" width="600px" :close-on-click-modal="false">
      <div class="review-content" v-if="currentReviewWord">
        <div class="audio-area">
          <el-button circle size="large" type="primary" @click="playWord(currentReviewWord.word)">
            <el-icon><VideoPlay /></el-icon>
          </el-button>
          <p>听音频，输入单词</p>
        </div>
        
        <div class="input-area">
          <el-input
            v-model="reviewInput"
            placeholder="输入你听到的单词"
            size="large"
            @keyup.enter="checkReviewAnswer"
            :disabled="reviewAnswered"
            ref="reviewInputRef"
          />
        </div>
        
        <div v-if="reviewAnswered" :class="['feedback', reviewCorrect ? 'correct' : 'wrong']">
          <p v-if="reviewCorrect">✓ 正确！</p>
          <p v-else>✗ 正确答案：<strong>{{ currentReviewWord.word }}</strong></p>
          <p class="translation">{{ currentReviewWord.translation }}</p>
        </div>
        
        <div class="review-progress">
          {{ reviewIndex + 1 }} / {{ reviewWords.length }}
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showReview = false">退出</el-button>
        <el-button v-if="!reviewAnswered" type="primary" @click="checkReviewAnswer">
          提交
        </el-button>
        <el-button v-else-if="reviewIndex < reviewWords.length - 1" type="primary" @click="nextReviewWord">
          下一个
        </el-button>
        <el-button v-else type="success" @click="finishReview">
          完成复习
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const wrongWords = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const showReview = ref(false)
const reviewWords = ref([])
const reviewIndex = ref(0)
const reviewInput = ref('')
const reviewAnswered = ref(false)
const reviewCorrect = ref(false)
const reviewInputRef = ref()

const currentReviewWord = computed(() => reviewWords.value[reviewIndex.value])

onMounted(() => {
  fetchWrongWords()
})

async function fetchWrongWords() {
  try {
    const res = await api.get('/api/practice/wrong-words', {
      params: {
        skip: (currentPage.value - 1) * pageSize.value,
        limit: pageSize.value
      }
    })
    wrongWords.value = res.data
    total.value = res.data.length // 简化处理
  } catch (e) {
    console.error(e)
  }
}

function playWord(word) {
  const utterance = new SpeechSynthesisUtterance(word)
  speechSynthesis.speak(utterance)
}

function getModeLabel(mode) {
  const labels = {
    listen: '听力',
    dictation: '听写',
    choice: '选择题',
    spelling: '拼写'
  }
  return labels[mode] || mode
}

function formatDate(date) {
  return dayjs(date).format('MM-DD HH:mm')
}

function startReview() {
  // 去重
  const uniqueWords = []
  const seen = new Set()
  for (const w of wrongWords.value) {
    if (!seen.has(w.word)) {
      seen.add(w.word)
      uniqueWords.push(w)
    }
  }
  
  reviewWords.value = uniqueWords.slice(0, 10) // 最多10个
  reviewIndex.value = 0
  reviewInput.value = ''
  reviewAnswered.value = false
  showReview.value = true
  
  nextTick(() => {
    playWord(currentReviewWord.value.word)
    reviewInputRef.value?.focus()
  })
}

function checkReviewAnswer() {
  if (!reviewInput.value.trim()) return
  
  reviewCorrect.value = reviewInput.value.toLowerCase().trim() === currentReviewWord.value.word.toLowerCase()
  reviewAnswered.value = true
}

function nextReviewWord() {
  reviewIndex.value++
  reviewInput.value = ''
  reviewAnswered.value = false
  
  nextTick(() => {
    playWord(currentReviewWord.value.word)
    reviewInputRef.value?.focus()
  })
}

function finishReview() {
  showReview.value = false
  ElMessage.success('复习完成！')
}
</script>

<style scoped lang="scss">
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.word-text {
  font-weight: 600;
  margin-right: 8px;
}

.wrong-answer {
  color: var(--danger-color);
  text-decoration: line-through;
}

.review-content {
  text-align: center;
  
  .audio-area {
    margin-bottom: 30px;
    
    p {
      margin-top: 12px;
      color: #666;
    }
  }
  
  .input-area {
    max-width: 300px;
    margin: 0 auto 20px;
    
    :deep(.el-input__inner) {
      text-align: center;
      font-size: 20px;
    }
  }
  
  .feedback {
    padding: 16px;
    border-radius: 8px;
    margin-bottom: 20px;
    
    &.correct {
      background: rgba(103, 194, 58, 0.1);
      color: var(--success-color);
    }
    
    &.wrong {
      background: rgba(245, 108, 108, 0.1);
      color: var(--danger-color);
    }
    
    strong {
      color: var(--primary-color);
    }
    
    .translation {
      color: #666;
      margin-top: 8px;
    }
  }
  
  .review-progress {
    color: #999;
  }
}
</style>
