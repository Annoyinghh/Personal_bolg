<template>
  <div class="post-container">
    <div class="post-card">
      <div v-if="loading" class="loading">
        加载中...
      </div>
      <template v-else-if="post">
        <h1 class="post-title">{{ post.title }}</h1>
        <div class="post-meta">
          <span class="author">作者：{{ post.author }}</span>
          <span class="date">发布时间：{{ formatDate(post.createdAt) }}</span>
        </div>
        <div class="post-content" v-html="post.content"></div>
      </template>
      <div v-else class="error">
        文章不存在或已被删除
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { usePostStore } from '@/stores/post'

const route = useRoute()
const postStore = usePostStore()
const post = ref(null)
const loading = ref(true)

const formatDate = (date) => {
  return new Date(date).toLocaleString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(async () => {
  try {
    const postId = route.params.id
    post.value = await postStore.getPost(postId)
  } catch (error) {
    console.error('获取文章失败:', error)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.post-container {
  max-width: 800px;
  margin: 2rem auto;
  padding: 0 1rem;
}

.post-card {
  background: var(--card-background);
  border-radius: 12px;
  padding: 2rem;
  box-shadow: var(--shadow);
}

.post-title {
  font-size: 2rem;
  color: var(--text-color);
  margin-bottom: 1rem;
}

.post-meta {
  display: flex;
  gap: 1rem;
  color: var(--text-color-light);
  margin-bottom: 2rem;
  font-size: 0.9rem;
}

.post-content {
  line-height: 1.8;
  color: var(--text-color);
}

.loading, .error {
  text-align: center;
  padding: 2rem;
  color: var(--text-color-light);
}
</style> 