<template>
  <div class="page-container">
    <div class="card book-info">
      <div class="book-header">
        <div>
          <h2>{{ book.name }}</h2>
          <p class="description">{{ book.description || '暂无描述' }}</p>
          <div class="tags">
            <el-tag :type="getDifficultyType(book.difficulty)">
              {{ getDifficultyLabel(book.difficulty) }}
            </el-tag>
            <el-tag type="info">{{ getCategoryLabel(book.category) }}</el-tag>
            <el-tag>{{ words.length }} 个单词</el-tag>
          </div>
        </div>
        <div class="actions">
          <el-button type="primary" size="large" @click="startPractice('listen')">
            <el-icon><Headset /></el-icon> 开始练习
          </el-button>
          <el-dropdown @command="startPractice">
            <el-button size="large">
              更多模式 <el-icon><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="listen">听力练习</el-dropdown-item>
                <el-dropdown-item command="dictation">听写模式</el-dropdown-item>
                <el-dropdown-item command="choice">选择题</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </div>
    
    <!-- 单词列表 -->
    <div class="card">
      <div class="card-header">
        <h3 class="card-title">单词列表</h3>
        <el-input 
          v-model="searchWord" 
          placeholder="搜索单词" 
          prefix-icon="Search"
          style="width: 200px"
          clearable
        />
      </div>
      
      <el-table :data="filteredWords" stripe>
        <el-table-column prop="word" label="单词" width="200">
          <template #default="{ row }">
            <span class="word-text">{{ row.word }}</span>
            <el-button link @click="playWord(row.word)">
              <el-icon><VideoPlay /></el-icon>
            </el-button>
          </template>
        </el-table-column>
        <el-table-column prop="phonetic" label="音标" width="150">
          <template #default="{ row }">
            <span v-if="row.phonetic">[{{ row.phonetic }}]</span>
          </template>
        </el-table-column>
        <el-table-column prop="translation" label="翻译" />
        <el-table-column prop="example_sentence" label="例句">
          <template #default="{ row }">
            <el-tooltip :content="row.example_translation" placement="top" v-if="row.example_sentence">
              <span class="example">{{ row.example_sentence }}</span>
            </el-tooltip>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'

const route = useRoute()
const router = useRouter()

const book = ref({})
const words = ref([])
const searchWord = ref('')

const filteredWords = computed(() => {
  if (!searchWord.value) return words.value
  const search = searchWord.value.toLowerCase()
  return words.value.filter(w => 
    w.word.toLowerCase().includes(search) || 
    w.translation.includes(search)
  )
})

onMounted(async () => {
  const bookId = route.params.id
  try {
    const bookRes = await api.get(`/api/words/books`)
    book.value = bookRes.data.find(b => b.id == bookId) || {}
    
    const wordsRes = await api.get(`/api/words/books/${bookId}/words`)
    words.value = wordsRes.data
  } catch (e) {
    console.error(e)
  }
})

function startPractice(mode) {
  const routes = {
    listen: '/practice',
    dictation: '/dictation',
    choice: '/choice'
  }
  router.push({ path: routes[mode], query: { bookId: route.params.id } })
}

function playWord(word) {
  const utterance = new SpeechSynthesisUtterance(word)
  speechSynthesis.speak(utterance)
}

function getDifficultyType(difficulty) {
  const types = { beginner: 'success', intermediate: 'warning', advanced: 'danger' }
  return types[difficulty] || 'info'
}

function getDifficultyLabel(difficulty) {
  const labels = { beginner: '初级', intermediate: '中级', advanced: '高级' }
  return labels[difficulty] || difficulty
}

function getCategoryLabel(category) {
  const labels = {
    daily: '日常', business: '商务', academic: '学术',
    travel: '旅游', technology: '科技', other: '其他'
  }
  return labels[category] || category
}
</script>

<style scoped lang="scss">
.book-info {
  .book-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  
  h2 {
    margin-bottom: 8px;
  }
  
  .description {
    color: #666;
    margin-bottom: 12px;
  }
  
  .tags {
    display: flex;
    gap: 8px;
  }
  
  .actions {
    display: flex;
    gap: 12px;
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.word-text {
  font-weight: 600;
  margin-right: 8px;
}

.example {
  color: #666;
  font-size: 13px;
  cursor: help;
}
</style>
