<template>
  <div class="main-wrapper">
    <div class="content-area">
      <div class="section-title">全部文章</div>
      <div v-if="articles.length === 0" class="empty-tip">暂无文章</div>
      <div v-else>
        <div v-for="article in articles" :key="article.id" class="article-card" @click="goToArticle(article.id)">
          <div class="article-header">
            <div class="article-title">{{ article.title }}</div>
            <div class="article-status" :class="{ 'published': article.published }">
              {{ article.published ? '已发布' : '草稿' }}
            </div>
          </div>
          <div class="article-meta">
            <span><i class="fas fa-user"></i> {{ article.authorName }}</span>
            <span><i class="fas fa-clock"></i> {{ formatDate(article.createdAt) }}</span>
            <span><i class="fas fa-eye"></i> {{ article.viewCount || 0 }} 阅读</span>
          </div>
          <div class="article-tags" v-if="article.tags && article.tags.length > 0">
            <span 
              v-for="tag in article.tags" 
              :key="tag" 
              class="tag"
              @click.stop="searchByTag(tag)"
            >
              #{{ tag }}
            </span>
          </div>
          <div class="article-summary" v-if="article.summary">
            {{ article.summary }}
          </div>
          <div class="article-summary" v-else>
            {{ article.content.substring(0, 120) }}...
          </div>
        </div>
      </div>
    </div>
    <div class="side-panel">
      <div class="card">
        <div class="section-title">热门文章</div>
        <div v-if="popularArticles.length === 0" class="empty-tip">暂无热门文章</div>
        <ul v-else class="side-list">
          <li v-for="article in popularArticles" :key="article.id" @click="goToArticle(article.id)">
            <span class="side-title">{{ article.title }}</span>
            <span class="side-views">{{ article.viewCount || 0 }} 阅读</span>
          </li>
        </ul>
      </div>
      <div class="card">
        <div class="section-title">标签云</div>
        <div class="tag-cloud">
          <span 
            v-for="tag in tagCloud" 
            :key="tag.name" 
            class="tag-cloud-item"
            :style="{ fontSize: tag.size + 'px' }"
            @click="searchByTag(tag.name)"
          >
            {{ tag.name }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const router = useRouter()
const articles = ref([])
const popularArticles = ref([])

const fetchArticles = async () => {
  try {
    const res = await api.get('/api/articles', { 
      params: { 
        page: 0, 
        size: 10, 
        sort: 'createdAt,desc',
        published: true // 只获取已发布的文章
      } 
    })
    articles.value = res.data.content || []
  } catch (error) {
    alert(error.response?.data?.message || '获取文章列表失败')
    console.error('获取文章列表失败:', error)
  }
}

const fetchPopularArticles = async () => {
  try {
    const res = await api.get('/api/articles/top')
    popularArticles.value = res.data
  } catch (error) {
    alert(error.response?.data?.message || '获取热门文章失败')
    console.error('获取热门文章失败:', error)
  }
}

const tagCloud = computed(() => {
  const tags = new Map()
  articles.value.forEach(article => {
    if (article.tags) {
      article.tags.forEach(tag => {
        tags.set(tag, (tags.get(tag) || 0) + 1)
      })
    }
  })
  
  return Array.from(tags.entries()).map(([name, count]) => ({
    name,
    size: Math.min(16 + count * 2, 24) // 根据使用次数调整字体大小
  }))
})

const searchByTag = (tag) => {
  router.push({
    path: '/articles',
    query: { tag }
  })
}

const goToArticle = id => router.push(`/articles/${id}`)
const formatDate = date => new Date(date).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })

onMounted(() => {
  fetchArticles()
  fetchPopularArticles()
})
</script>

<style scoped>
.main-wrapper {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  background: #f4f6fa;
  min-height: 100vh;
  padding: 40px 0;
  gap: 40px;
}

.content-area {
  flex: 2;
  max-width: 700px;
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.side-panel {
  flex: 1;
  max-width: 320px;
  min-width: 260px;
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.card {
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.07);
  padding: 32px 28px;
}

.section-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 18px;
  color: #1976d2;
  border-left: 3px solid #1976d2;
  padding-left: 10px;
}

.article-card {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  padding: 22px 20px;
  margin-bottom: 18px;
  cursor: pointer;
  transition: box-shadow 0.2s;
}

.article-card:hover {
  box-shadow: 0 4px 16px rgba(25,118,210,0.08);
}

.article-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.article-title {
  font-size: 1.13rem;
  font-weight: 500;
  color: #222;
  flex: 1;
}

.article-status {
  font-size: 0.9rem;
  padding: 4px 8px;
  border-radius: 4px;
  background: #f5f5f5;
  color: #666;
}

.article-status.published {
  background: #e3f2fd;
  color: #1976d2;
}

.article-meta {
  color: #999;
  font-size: 0.97rem;
  margin-bottom: 8px;
  display: flex;
  gap: 18px;
}

.article-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 8px 0;
}

.tag {
  background: #e3f2fd;
  color: #1976d2;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s;
}

.tag:hover {
  background: #bbdefb;
}

.article-summary {
  color: #666;
  font-size: 0.98rem;
  line-height: 1.6;
}

.empty-tip {
  color: #bbb;
  text-align: center;
  padding: 24px 0;
  background: #f4f6fa;
  border-radius: 8px;
  font-size: 1.05rem;
}

.side-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.side-list li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: color 0.2s;
}

.side-list li:last-child {
  border-bottom: none;
}

.side-title {
  color: #333;
  font-size: 1rem;
  flex: 1;
  margin-right: 10px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.side-views {
  color: #999;
  font-size: 0.95rem;
}

.side-list li:hover .side-title {
  color: #1976d2;
}

.tag-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 8px 0;
}

.tag-cloud-item {
  color: #1976d2;
  cursor: pointer;
  transition: all 0.3s;
  padding: 4px 8px;
  border-radius: 4px;
  background: #e3f2fd;
}

.tag-cloud-item:hover {
  background: #bbdefb;
  transform: scale(1.05);
}

@media (max-width: 900px) {
  .main-wrapper { 
    flex-direction: column; 
    gap: 0; 
    padding: 20px 0; 
  }
  .side-panel { 
    width: 100%; 
    min-width: 0; 
    max-width: 100%; 
    margin-top: 32px; 
  }
}

@media (max-width: 600px) {
  .main-wrapper { 
    padding: 8px 0; 
  }
  .content-area, .side-panel { 
    max-width: 100%; 
    padding: 0 4px; 
  }
  .card, .article-card { 
    padding: 14px 6px; 
  }
}
</style> 