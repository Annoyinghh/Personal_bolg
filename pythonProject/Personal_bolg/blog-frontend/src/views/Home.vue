<template>
  <div class="home-container">
    <div class="welcome-section">
      <h1>欢迎来到薛梓炫博客</h1>
      <p>在这里分享技术、生活和思考</p>
    </div>
    
    <div class="latest-articles">
      <h2>最新文章</h2>
      <div v-if="latestArticles.length === 0" class="empty-tip">暂无文章</div>
      <div v-else class="article-list">
        <div v-for="article in latestArticles" :key="article.id" class="article-card" @click="goToArticle(article.id)">
          <div class="article-title">{{ article.title }}</div>
          <div class="article-meta">
            <span>{{ article.authorName }}</span>
            <span>{{ formatDate(article.createdAt) }}</span>
            <span>{{ article.viewCount }} 阅读</span>
          </div>
          <div class="article-summary">{{ article.content.substring(0, 120) }}...</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const router = useRouter()
const latestArticles = ref([])

const fetchLatestArticles = async () => {
  const res = await api.get('/api/articles', { params: { page: 0, size: 5, sort: 'createdAt,desc' } })
  latestArticles.value = res.data.content || []
}

const goToArticle = id => router.push(`/articles/${id}`)
const formatDate = date => new Date(date).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })

onMounted(() => {
  fetchLatestArticles()
})
</script>

<style scoped>
.home-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px;
}

.welcome-section {
  text-align: center;
  margin-bottom: 48px;
  padding: 48px 0;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.07);
}

.welcome-section h1 {
  font-size: 2.2rem;
  color: #1976d2;
  margin-bottom: 16px;
}

.welcome-section p {
  font-size: 1.1rem;
  color: #666;
}

.latest-articles {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.07);
}

.latest-articles h2 {
  font-size: 1.4rem;
  color: #333;
  margin-bottom: 24px;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

.article-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.article-card {
  padding: 20px;
  border-radius: 8px;
  background: #f8f9fa;
  cursor: pointer;
  transition: all 0.3s;
}

.article-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.article-title {
  font-size: 1.2rem;
  font-weight: 500;
  color: #333;
  margin-bottom: 8px;
}

.article-meta {
  display: flex;
  gap: 16px;
  color: #999;
  font-size: 0.9rem;
  margin-bottom: 8px;
}

.article-summary {
  color: #666;
  font-size: 0.95rem;
  line-height: 1.6;
}

.empty-tip {
  text-align: center;
  padding: 32px;
  color: #999;
  background: #f8f9fa;
  border-radius: 8px;
}
</style> 