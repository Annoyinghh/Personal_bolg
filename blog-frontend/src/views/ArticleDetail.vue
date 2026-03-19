<template>
  <div class="blog-container">
    <main class="blog-main">
      <section class="blog-articles">
        <div class="blog-article-card detail-card">
          <div class="article-header">
            <h2 class="blog-article-title">{{ article?.title }}</h2>
            <div class="article-status" :class="{ 'published': article?.published }">
              {{ article?.published ? '已发布' : '草稿' }}
            </div>
          </div>
          <div class="blog-article-meta">
            <span><i class="fas fa-user"></i> {{ article?.authorName }}</span>
            <span><i class="fas fa-clock"></i> {{ formatDate(article?.createdAt) }}</span>
            <span><i class="fas fa-eye"></i> {{ article?.viewCount || 0 }}</span>
          </div>
          <div class="blog-article-tags" v-if="article?.tags && article.tags.length > 0">
            <span 
              v-for="tag in article.tags" 
              :key="tag" 
              class="tag"
              @click="searchByTag(tag)"
            >
              #{{ tag }}
            </span>
          </div>
          <div class="blog-article-content" v-html="article?.content"></div>
        </div>
        <div class="blog-article-card comment-card">
          <h3 class="blog-section-title">评论</h3>
          <div v-if="isLoggedIn" class="comment-form">
            <textarea v-model="newComment" placeholder="写下你的评论..." rows="3"></textarea>
            <button @click="submitComment" :disabled="!newComment.trim()">发表评论</button>
          </div>
          <div v-else class="comment-login">请登录后发表评论</div>
          <div v-if="comments.length === 0" class="blog-empty">暂无评论</div>
          <div v-else class="comment-list">
            <div v-for="comment in comments" :key="comment.id" class="comment-item">
              <div class="comment-header">
                <span class="comment-author">{{ comment.authorName }}</span>
                <span class="comment-time">{{ formatDate(comment.createdAt) }}</span>
              </div>
              <div class="comment-content">{{ comment.content }}</div>
            </div>
          </div>
        </div>
      </section>
      <aside class="blog-sidebar">
        <div class="blog-sidebar-block">
          <h3 class="blog-sidebar-title">热门文章</h3>
          <div v-if="popularArticles.length === 0" class="blog-empty">暂无热门文章</div>
          <ul v-else class="blog-popular-list">
            <li v-for="article in popularArticles" :key="article.id" @click="goToArticle(article.id)">
              <span class="blog-popular-title">{{ article.title }}</span>
              <span class="blog-popular-views"><i class="fas fa-eye"></i> {{ article.viewCount || 0 }}</span>
            </li>
          </ul>
        </div>
      </aside>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const article = ref(null)
const comments = ref([])
const popularArticles = ref([])
const newComment = ref('')
const isLoggedIn = computed(() => userStore.isLoggedIn)

const fetchArticle = async () => {
  try {
    const response = await api.get(`/api/articles/${route.params.id}`)
    article.value = response.data
  } catch (error) {
    alert(error.response?.data?.message || '获取文章详情失败')
    console.error('获取文章详情失败:', error)
  }
}

const fetchComments = async () => {
  try {
    const response = await api.get(`/api/articles/${route.params.id}/comments`)
    comments.value = response.data.content || []
  } catch (error) {
    alert(error.response?.data?.message || '获取评论列表失败')
    console.error('获取评论列表失败:', error)
  }
}

const fetchPopularArticles = async () => {
  try {
    const response = await api.get('/api/articles/top')
    popularArticles.value = response.data
  } catch (error) {
    alert(error.response?.data?.message || '获取热门文章失败')
    console.error('获取热门文章失败:', error)
  }
}

const submitComment = async () => {
  if (!newComment.value.trim()) return
  try {
    await api.post(`/api/articles/${route.params.id}/comments`, { content: newComment.value })
    newComment.value = ''
    await fetchComments()
  } catch (error) {
    alert(error.response?.data?.message || '提交评论失败')
    console.error('提交评论失败:', error)
  }
}

const searchByTag = (tag) => {
  router.push({
    path: '/articles',
    query: { tag }
  })
}

const goToArticle = (id) => {
  router.push(`/articles/${id}`)
}

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

watch(
  () => route.params.id,
  (newId, oldId) => {
    if (newId && newId !== oldId) {
      fetchArticle()
      fetchComments()
    }
  },
  { immediate: true }
)

onMounted(() => {
  fetchPopularArticles()
})
</script>

<style scoped>
.blog-container {
  width: 100%;
  min-height: 100vh;
  background: #f7f8fa;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.blog-main {
  display: flex;
  width: 100%;
  max-width: 1200px;
  margin: 40px auto 0 auto;
  gap: 32px;
  align-items: flex-start;
  box-sizing: border-box;
  padding: 0 24px 48px 24px;
}

.blog-articles {
  flex: 2;
}

.blog-sidebar {
  flex: 1;
  min-width: 280px;
  max-width: 350px;
}

.blog-article-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  padding: 28px 24px;
  margin-bottom: 24px;
}

.detail-card {
  margin-bottom: 32px;
}

.article-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.blog-article-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #222;
  margin: 0;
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

.blog-article-meta {
  color: #888;
  font-size: 0.98rem;
  margin-bottom: 18px;
  display: flex;
  gap: 24px;
}

.blog-article-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 18px;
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

.blog-article-content {
  color: #333;
  font-size: 1.1rem;
  line-height: 1.8;
  margin-bottom: 8px;
  word-break: break-word;
}

.comment-card {
  padding: 24px 20px;
}

.blog-section-title {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 18px;
  color: #222;
  border-left: 3px solid #1890ff;
  padding-left: 10px;
}

.comment-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 18px;
}

.comment-form textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  resize: vertical;
  font-size: 1rem;
}

.comment-form button {
  align-self: flex-end;
  padding: 8px 18px;
  background-color: #1890ff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
}

.comment-form button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.comment-login {
  text-align: center;
  color: #888;
  margin-bottom: 18px;
}

.comment-list {
  margin-top: 10px;
}

.comment-item {
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
}

.comment-author {
  font-weight: bold;
  color: #1890ff;
}

.comment-time {
  color: #999;
  font-size: 0.95rem;
}

.comment-content {
  color: #333;
  font-size: 1rem;
  line-height: 1.6;
}

.blog-sidebar-block {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  padding: 20px 16px;
}

.blog-sidebar-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 18px;
  color: #222;
  border-left: 3px solid #1890ff;
  padding-left: 10px;
}

.blog-popular-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.blog-popular-list li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: color 0.2s;
}

.blog-popular-list li:last-child {
  border-bottom: none;
}

.blog-popular-title {
  color: #333;
  font-size: 1rem;
  flex: 1;
  margin-right: 10px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.blog-popular-views {
  color: #999;
  font-size: 0.95rem;
  display: flex;
  align-items: center;
  gap: 4px;
}

.blog-popular-list li:hover .blog-popular-title {
  color: #1890ff;
}

.blog-empty {
  color: #aaa;
  text-align: center;
  padding: 32px 0;
  background: #f8f9fa;
  border-radius: 8px;
  font-size: 1.1rem;
}

@media (max-width: 900px) {
  .blog-main {
    flex-direction: column;
    gap: 0;
    padding: 0 8px 32px 8px;
  }
  .blog-sidebar {
    width: 100%;
    min-width: 0;
    max-width: 100%;
    margin-top: 32px;
  }
}

@media (max-width: 600px) {
  .blog-main {
    padding: 0 2px 24px 2px;
  }
  .blog-article-card {
    padding: 14px 6px;
  }
  .blog-sidebar-block {
    padding: 10px 2px;
  }
}
</style> 