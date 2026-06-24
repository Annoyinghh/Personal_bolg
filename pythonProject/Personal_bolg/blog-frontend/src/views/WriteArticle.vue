<template>
  <div class="write-container">
    <div class="write-header">
      <h1>写文章</h1>
    </div>
    
    <div class="write-form">
      <div class="form-group">
        <label for="title">文章标题</label>
        <input 
          id="title"
          v-model="title" 
          type="text" 
          placeholder="请输入文章标题（最多50个字符）" 
          class="title-input"
          maxlength="50"
        >
        <div class="title-counter">{{ title.length }}/50</div>
      </div>
      
      <div class="form-group">
        <label for="content">文章内容</label>
        <textarea 
          id="content"
          v-model="content" 
          placeholder="请输入文章内容..." 
          class="content-input"
        ></textarea>
      </div>
      
      <div class="form-group">
        <label for="tags">文章标签</label>
        <div class="tags-input-container">
          <div class="tags-list">
            <span 
              v-for="(tag, index) in tags" 
              :key="index" 
              class="tag"
            >
              {{ tag }}
              <button 
                class="tag-remove" 
                @click="removeTag(index)"
              >×</button>
            </span>
          </div>
          <input
            id="tags"
            v-model="tagInput"
            type="text"
            placeholder="输入标签后按回车添加（最多5个标签）"
            class="tags-input"
            @keydown.enter.prevent="addTag"
            :disabled="tags.length >= 5"
          >
        </div>
        <div class="tags-hint">最多添加5个标签，每个标签不超过10个字符</div>
      </div>
      
      <div class="form-group">
        <label class="checkbox-label">
          <input 
            type="checkbox"
            v-model="published"
          >
          立即发布
        </label>
      </div>
      
      <div class="form-actions">
        <button class="btn-cancel" @click="goBack">取消</button>
        <button 
          class="btn-submit" 
          @click="submitArticle" 
          :disabled="!canSubmit"
        >
          {{ submitting ? '发布中...' : '发布文章' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePostStore } from '@/stores/post'

const router = useRouter()
const authStore = useAuthStore()
const postStore = usePostStore()

const title = ref('')
const content = ref('')
const published = ref(true)
const submitting = ref(false)
const tags = ref([])
const tagInput = ref('')

const canSubmit = computed(() => {
  return title.value.trim() && 
         content.value.trim() && 
         title.value.length <= 50 && 
         !submitting.value
})

const addTag = () => {
  const tag = tagInput.value.trim()
  if (!tag) return
  
  if (tag.length > 10) {
    alert('标签长度不能超过10个字符')
    return
  }
  
  if (tags.value.includes(tag)) {
    alert('该标签已存在')
    return
  }
  
  if (tags.value.length >= 5) {
    alert('最多只能添加5个标签')
    return
  }
  
  tags.value.push(tag)
  tagInput.value = ''
}

const removeTag = (index) => {
  tags.value.splice(index, 1)
}

const submitArticle = async () => {
  if (!authStore.isAuthenticated) {
    router.push('/login')
    return
  }

  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  try {
    await postStore.createPost({
      title: title.value.trim(),
      content: content.value.trim(),
      published: published.value,
      tags: tags.value
    })
    alert('文章发布成功！')
    router.push('/articles')
  } catch (error) {
    console.error('发布文章失败:', error)
    alert(error.response?.data?.message || '发布失败，请重试')
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  if (title.value || content.value) {
    if (confirm('确定要离开吗？未保存的内容将会丢失。')) {
      router.back()
    }
  } else {
    router.back()
  }
}
</script>

<style scoped>
.write-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px;
}

.write-header {
  margin-bottom: 32px;
}

.write-header h1 {
  font-size: 1.8rem;
  color: #333;
  margin: 0;
}

.write-form {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.07);
}

.form-group {
  margin-bottom: 24px;
  position: relative;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #333;
  font-weight: 500;
}

.title-input {
  width: 100%;
  padding: 12px 16px;
  font-size: 1.2rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  transition: all 0.3s;
}

.title-input:focus {
  border-color: #1976d2;
  outline: none;
  box-shadow: 0 0 0 3px rgba(25,118,210,0.1);
}

.title-counter {
  position: absolute;
  right: 0;
  top: 0;
  font-size: 0.9rem;
  color: #666;
}

.content-input {
  width: 100%;
  height: 400px;
  padding: 16px;
  font-size: 1rem;
  line-height: 1.6;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  resize: vertical;
  transition: all 0.3s;
}

.content-input:focus {
  border-color: #1976d2;
  outline: none;
  box-shadow: 0 0 0 3px rgba(25,118,210,0.1);
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-label input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
  margin-top: 32px;
}

.btn-cancel, .btn-submit {
  padding: 10px 24px;
  border-radius: 6px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-cancel {
  background: #f5f5f5;
  color: #666;
  border: none;
}

.btn-cancel:hover {
  background: #e0e0e0;
}

.btn-submit {
  background: #1976d2;
  color: #fff;
  border: none;
}

.btn-submit:hover {
  background: #1565c0;
}

.btn-submit:disabled {
  background: #bdbdbd;
  cursor: not-allowed;
}

@media (max-width: 600px) {
  .write-container {
    padding: 16px;
  }
  
  .write-form {
    padding: 16px;
  }
  
  .content-input {
    height: 300px;
  }
}

.tags-input-container {
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  padding: 8px;
  background: #fff;
  transition: all 0.3s;
}

.tags-input-container:focus-within {
  border-color: #1976d2;
  box-shadow: 0 0 0 3px rgba(25,118,210,0.1);
}

.tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 8px;
}

.tag {
  background: #e3f2fd;
  color: #1976d2;
  padding: 4px 8px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 0.9rem;
}

.tag-remove {
  background: none;
  border: none;
  color: #1976d2;
  cursor: pointer;
  padding: 0 2px;
  font-size: 1.2rem;
  line-height: 1;
}

.tag-remove:hover {
  color: #1565c0;
}

.tags-input {
  width: 100%;
  border: none;
  outline: none;
  padding: 4px;
  font-size: 1rem;
}

.tags-input:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
}

.tags-hint {
  font-size: 0.9rem;
  color: #666;
  margin-top: 4px;
}
</style> 