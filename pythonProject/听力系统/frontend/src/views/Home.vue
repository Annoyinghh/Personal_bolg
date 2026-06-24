<template>
  <div class="page-container">
    <!-- 欢迎区域 -->
    <div class="welcome-section card">
      <h1>欢迎使用听力练习系统</h1>
      <p>提升你的听力能力，掌握更多词汇</p>
      
      <div class="quick-actions">
        <el-button type="primary" size="large" @click="$router.push('/practice')">
          <el-icon><Headset /></el-icon>
          开始练习
        </el-button>
        <el-button size="large" @click="$router.push('/wordbooks')">
          <el-icon><Collection /></el-icon>
          浏览词库
        </el-button>
      </div>
    </div>
    
    <!-- 练习模式选择 -->
    <div class="card">
      <h2 class="card-title">选择练习模式</h2>
      <div class="mode-selector">
        <div class="mode-card" @click="$router.push('/practice')">
          <div class="mode-icon">🎧</div>
          <div class="mode-name">听力练习</div>
          <div class="mode-desc">听音频，学单词</div>
        </div>
        <div class="mode-card" @click="$router.push('/dictation')">
          <div class="mode-icon">✍️</div>
          <div class="mode-name">听写模式</div>
          <div class="mode-desc">听音频，写单词</div>
        </div>
        <div class="mode-card" @click="$router.push('/choice')">
          <div class="mode-icon">📝</div>
          <div class="mode-name">选择题</div>
          <div class="mode-desc">听音频，选答案</div>
        </div>
        <div class="mode-card" @click="$router.push('/wrong-words')">
          <div class="mode-icon">📖</div>
          <div class="mode-name">错题复习</div>
          <div class="mode-desc">巩固薄弱单词</div>
        </div>
      </div>
    </div>
    
    <!-- 统计概览 -->
    <div class="card" v-if="authStore.isLoggedIn">
      <h2 class="card-title">学习概览</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-value">{{ authStore.user?.total_words || 0 }}</div>
          <div class="stat-label">已学单词</div>
        </div>
        <div class="stat-card success">
          <div class="stat-value">{{ formatTime(authStore.user?.total_time || 0) }}</div>
          <div class="stat-label">学习时长</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-value">{{ authStore.user?.streak_days || 0 }}</div>
          <div class="stat-label">连续学习天数</div>
        </div>
        <div class="stat-card danger">
          <div class="stat-value">Lv.{{ authStore.user?.level || 1 }}</div>
          <div class="stat-label">当前等级</div>
        </div>
      </div>
    </div>
    
    <!-- 热门词库 -->
    <div class="card">
      <h2 class="card-title">热门词库</h2>
      <el-row :gutter="16">
        <el-col :span="8" v-for="book in hotBooks" :key="book.id">
          <el-card shadow="hover" @click="$router.push(`/wordbooks/${book.id}`)">
            <template #header>
              <div class="book-header">
                <span>{{ book.name }}</span>
                <el-tag size="small">{{ book.difficulty }}</el-tag>
              </div>
            </template>
            <p>{{ book.description || '暂无描述' }}</p>
            <div class="book-stats">
              <span>{{ book.word_count }} 个单词</span>
              <span>{{ book.download_count }} 次下载</span>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import api from '../api'

const authStore = useAuthStore()
const hotBooks = ref([])

onMounted(async () => {
  try {
    const res = await api.get('/api/words/books', { params: { limit: 6 } })
    hotBooks.value = res.data
  } catch (e) {
    console.error(e)
  }
})

function formatTime(seconds) {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  if (hours > 0) return `${hours}h ${minutes}m`
  return `${minutes}m`
}
</script>

<style scoped lang="scss">
.welcome-section {
  text-align: center;
  padding: 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  
  h1 {
    font-size: 32px;
    margin-bottom: 12px;
  }
  
  p {
    font-size: 16px;
    opacity: 0.9;
    margin-bottom: 24px;
  }
  
  .quick-actions {
    display: flex;
    gap: 16px;
    justify-content: center;
  }
}

.mode-card {
  .mode-desc {
    font-size: 12px;
    color: #999;
    margin-top: 4px;
  }
}

.book-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.book-stats {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  font-size: 12px;
  color: #999;
}

.el-card {
  cursor: pointer;
  margin-bottom: 16px;
}
</style>
