<template>
  <div class="page-container">
    <div class="page-header">
      <h2>词库中心</h2>
      <el-button type="primary" @click="showCreateDialog = true" v-if="authStore.isLoggedIn">
        <el-icon><Plus /></el-icon> 创建词库
      </el-button>
    </div>
    
    <!-- 筛选 -->
    <div class="card filter-card">
      <el-form :inline="true">
        <el-form-item label="难度">
          <el-select v-model="filters.difficulty" placeholder="全部" clearable>
            <el-option label="初级" value="beginner" />
            <el-option label="中级" value="intermediate" />
            <el-option label="高级" value="advanced" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="filters.category" placeholder="全部" clearable>
            <el-option label="日常" value="daily" />
            <el-option label="商务" value="business" />
            <el-option label="学术" value="academic" />
            <el-option label="旅游" value="travel" />
            <el-option label="科技" value="technology" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button @click="fetchBooks">筛选</el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <!-- 词库列表 -->
    <el-row :gutter="20">
      <el-col :span="8" v-for="book in books" :key="book.id">
        <el-card shadow="hover" class="book-card" @click="$router.push(`/wordbooks/${book.id}`)">
          <template #header>
            <div class="book-header">
              <span class="book-name">{{ book.name }}</span>
              <el-tag :type="getDifficultyType(book.difficulty)" size="small">
                {{ getDifficultyLabel(book.difficulty) }}
              </el-tag>
            </div>
          </template>
          <p class="book-desc">{{ book.description || '暂无描述' }}</p>
          <div class="book-meta">
            <span><el-icon><Document /></el-icon> {{ book.word_count }} 个单词</span>
            <span><el-icon><Download /></el-icon> {{ book.download_count }} 次下载</span>
          </div>
          <div class="book-category">
            <el-tag type="info" size="small">{{ getCategoryLabel(book.category) }}</el-tag>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-empty v-if="books.length === 0" description="暂无词库" />
    
    <!-- 创建词库对话框 -->
    <el-dialog v-model="showCreateDialog" title="创建词库" width="600px">
      <el-form :model="newBook" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="newBook.name" placeholder="词库名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newBook.description" type="textarea" rows="3" placeholder="词库描述" />
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="newBook.difficulty">
            <el-option label="初级" value="beginner" />
            <el-option label="中级" value="intermediate" />
            <el-option label="高级" value="advanced" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="newBook.category">
            <el-option label="日常" value="daily" />
            <el-option label="商务" value="business" />
            <el-option label="学术" value="academic" />
            <el-option label="旅游" value="travel" />
            <el-option label="科技" value="technology" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="newBook.is_public" />
        </el-form-item>
        <el-form-item label="单词">
          <el-input 
            v-model="newBook.words" 
            type="textarea" 
            rows="6" 
            placeholder="每行一个单词"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createBook" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import api from '../api'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const books = ref([])
const showCreateDialog = ref(false)
const creating = ref(false)

const filters = reactive({
  difficulty: '',
  category: ''
})

const newBook = reactive({
  name: '',
  description: '',
  difficulty: 'beginner',
  category: 'other',
  is_public: true,
  words: ''
})

onMounted(() => {
  fetchBooks()
})

async function fetchBooks() {
  try {
    const params = {}
    if (filters.difficulty) params.difficulty = filters.difficulty
    if (filters.category) params.category = filters.category
    
    const res = await api.get('/api/words/books', { params })
    books.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function createBook() {
  if (!newBook.name) {
    ElMessage.warning('请输入词库名称')
    return
  }
  
  creating.value = true
  try {
    // 先批量创建单词
    const words = newBook.words.split('\n').filter(w => w.trim())
    let wordIds = []
    
    if (words.length > 0) {
      const wordsRes = await api.post('/api/words/batch', words, {
        params: {
          difficulty: newBook.difficulty,
          category: newBook.category
        }
      })
      wordIds = wordsRes.data.map(w => w.id)
    }
    
    // 创建词库
    await api.post('/api/words/books', {
      name: newBook.name,
      description: newBook.description,
      difficulty: newBook.difficulty,
      category: newBook.category,
      is_public: newBook.is_public,
      word_ids: wordIds
    })
    
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    fetchBooks()
    
    // 重置表单
    Object.assign(newBook, {
      name: '',
      description: '',
      difficulty: 'beginner',
      category: 'other',
      is_public: true,
      words: ''
    })
  } finally {
    creating.value = false
  }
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
    travel: '旅游', technology: '科技', medical: '医学',
    legal: '法律', other: '其他'
  }
  return labels[category] || category
}
</script>

<style scoped lang="scss">
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-card {
  margin-bottom: 20px;
}

.book-card {
  margin-bottom: 20px;
  cursor: pointer;
  
  .book-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .book-name {
    font-weight: 600;
  }
  
  .book-desc {
    color: #666;
    font-size: 14px;
    margin-bottom: 12px;
    height: 40px;
    overflow: hidden;
  }
  
  .book-meta {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #999;
    margin-bottom: 8px;
    
    span {
      display: flex;
      align-items: center;
      gap: 4px;
    }
  }
}
</style>
