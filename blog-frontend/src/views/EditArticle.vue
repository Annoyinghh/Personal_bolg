<template>
  <div class="edit-container">
    <div class="edit-card">
      <h1>编辑文章</h1>
      <div v-if="loading" class="loading">
        加载中...
      </div>
      <template v-else>
        <form @submit.prevent="handleSubmit" class="edit-form">
          <div class="form-group">
            <label for="title">标题</label>
            <input 
              id="title"
              v-model="article.title"
              type="text"
              required
              placeholder="请输入文章标题"
            >
          </div>
          
          <div class="form-group">
            <label for="content">内容</label>
            <textarea
              id="content"
              v-model="article.content"
              required
              placeholder="请输入文章内容"
              rows="10"
            ></textarea>
          </div>

          <div class="form-group">
            <label for="tags">标签 <span class="tag-limit">(最多5个)</span></label>
            <div class="tags-input-container">
              <div class="tags-list">
                <span 
                  v-for="(tag, index) in article.tags" 
                  :key="index" 
                  class="tag"
                >
                  #{{ tag }}
                  <button 
                    type="button" 
                    class="tag-remove" 
                    @click="removeTag(index)"
                  >×</button>
                </span>
              </div>
              <input
                id="tags"
                v-model="newTag"
                type="text"
                :placeholder="article.tags.length >= 5 ? '已达到最大标签数量' : '输入标签后按回车添加'"
                @keydown.enter.prevent="addTag"
                :disabled="article.tags.length >= 5"
              >
            </div>
          </div>

          <div class="form-group">
            <label>
              <input 
                type="checkbox"
                v-model="article.published"
              >
              立即发布
            </label>
          </div>

          <div class="form-actions">
            <button type="submit" class="btn-primary" :disabled="submitting">
              {{ submitting ? '保存中...' : '保存' }}
            </button>
            <button type="button" class="btn-secondary" @click="goBack">
              取消
            </button>
          </div>
        </form>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePostStore } from '@/stores/post'

const route = useRoute()
const router = useRouter()
const postStore = usePostStore()

const article = ref({
  title: '',
  content: '',
  published: false,
  tags: []
})
const newTag = ref('')
const loading = ref(true)
const submitting = ref(false)

const fetchArticle = async () => {
  try {
    const post = await postStore.getPost(route.params.id)
    article.value = {
      title: post.title,
      content: post.content,
      published: post.published,
      tags: post.tags || []
    }
  } catch (error) {
    console.error('获取文章失败:', error)
    alert('获取文章失败，请重试')
    router.push('/profile')
  } finally {
    loading.value = false
  }
}

const addTag = () => {
  const tag = newTag.value.trim()
  if (tag && !article.value.tags.includes(tag)) {
    if (article.value.tags.length >= 5) {
      alert('最多只能添加5个标签')
      return
    }
    article.value.tags.push(tag)
    newTag.value = ''
  }
}

const removeTag = (index) => {
  article.value.tags.splice(index, 1)
}

const handleSubmit = async () => {
  if (!article.value.title.trim() || !article.value.content.trim()) {
    alert('标题和内容不能为空')
    return
  }

  submitting.value = true
  try {
    await postStore.updatePost(route.params.id, article.value)
    alert('文章更新成功！')
    router.push('/profile')
  } catch (error) {
    alert('更新失败：' + (error.response?.data?.message || '未知错误'))
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchArticle()
})
</script>

<style scoped>
.edit-container {
  max-width: 800px;
  margin: 2rem auto;
  padding: 0 1rem;
}

.edit-card {
  background: var(--card-background);
  border-radius: 12px;
  padding: 2rem;
  box-shadow: var(--shadow);
}

.edit-card h1 {
  color: var(--primary-color);
  margin-bottom: 2rem;
  font-size: 1.8rem;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  color: var(--text-color);
  font-weight: 500;
}

.form-group input[type="text"],
.form-group textarea {
  padding: 0.75rem;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.3s;
}

.form-group input[type="text"]:focus,
.form-group textarea:focus {
  border-color: var(--primary-color);
  outline: none;
  box-shadow: 0 0 0 3px rgba(25,118,210,0.1);
}

.form-group textarea {
  resize: vertical;
  min-height: 200px;
}

.tags-input-container {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.tag {
  display: inline-flex;
  align-items: center;
  background: #e3f2fd;
  color: #1976d2;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.9rem;
}

.tag-remove {
  background: none;
  border: none;
  color: #1976d2;
  margin-left: 4px;
  padding: 0 4px;
  cursor: pointer;
  font-size: 1.1rem;
  line-height: 1;
}

.tag-remove:hover {
  color: #1565c0;
}

.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}

.btn-primary,
.btn-secondary {
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary {
  background: var(--primary-color);
  color: white;
  border: none;
}

.btn-primary:hover {
  background: #1565c0;
}

.btn-primary:disabled {
  background: #bdbdbd;
  cursor: not-allowed;
}

.btn-secondary {
  background: #e0e0e0;
  color: #333;
  border: none;
}

.btn-secondary:hover {
  background: #bdbdbd;
}

.loading {
  text-align: center;
  padding: 2rem;
  color: var(--text-color-light);
}

.tag-limit {
  color: #999;
  font-size: 0.9rem;
  font-weight: normal;
}

.tags-input-container input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}
</style> 