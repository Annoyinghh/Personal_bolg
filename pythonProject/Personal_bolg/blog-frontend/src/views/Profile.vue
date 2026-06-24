<template>
  <div class="profile-container">
    <div class="profile-card">
      <h1>个人中心</h1>
      <div v-if="loading" class="loading">
        加载中...
      </div>
      <template v-else-if="user">
        <div class="profile-info">
          <div class="info-item">
            <span class="label">用户名：</span>
            <span class="value">{{ user.username }}</span>
          </div>
          <div class="info-item">
            <span class="label">昵称：</span>
            <template v-if="isEditingNickname">
              <input type="text" v-model="editableUser.nickname">
              <button @click="saveNickname">保存</button>
              <button @click="cancelEditing">取消</button>
            </template>
            <template v-else>
              <span class="value">{{ user.nickname }}</span>
              <button @click="startEditingNickname">修改</button>
            </template>
          </div>
          <div class="info-item">
            <span class="label">邮箱：</span>
            <span class="value">{{ user.email }}</span>
          </div>
          <div class="info-item">
            <span class="label">人脸识别：</span>
            <template v-if="hasFaceInfo">
              <span class="value">已注册</span>
              <button @click="reRegisterFace" class="edit-btn">重新注册</button>
            </template>
            <template v-else>
              <span class="value">未注册</span>
              <button @click="registerFace" class="edit-btn">注册人脸</button>
            </template>
          </div>
          <!-- 注册时间如果需要，可以根据 UserDTO 字段和 formatDate 方法添加 -->
          <!-- <div class="info-item">
            <span class="label">注册时间：</span>
            <span class="value">{{ formatDate(user.createdAt) }}</span>
          </div> -->
        </div>
        
        <div class="my-posts">
          <h2>我的文章</h2>
          <div v-if="posts.length === 0" class="no-posts">
            还没有发布过文章
          </div>
          <div v-else class="post-list">
            <div v-for="post in posts" :key="post.id" class="post-item">
              <router-link :to="`/articles/${post.id}`" class="post-title">
                {{ post.title }}
              </router-link>
              <div class="post-actions">
                <router-link :to="`/edit/${post.id}`" class="edit-btn">编辑</router-link>
                <button @click="confirmDelete(post)" class="delete-btn">删除</button>
              </div>
            </div>
          </div>
        </div>
      </template>
      <div v-else class="error">
        获取用户信息失败，请重新登录
      </div>
    </div>
  </div>
  <!-- 添加人脸上传对话框 -->
  <div v-if="showFaceUpload" class="face-upload-modal">
    <div class="face-upload-content">
      <h2>注册人脸</h2>
      <div class="face-upload-area" 
           @click="triggerFileInput"
           @dragover.prevent
           @drop.prevent="handleFileDrop">
        <input 
          type="file" 
          ref="fileInput" 
          accept="image/*" 
          style="display: none"
          @change="handleFileSelect"
        >
        <div v-if="!selectedImage" class="upload-placeholder">
          <i class="fas fa-camera"></i>
          <p>点击或拖拽图片到此处</p>
        </div>
        <div v-else class="preview-container">
          <img :src="selectedImage" alt="预览图" class="preview-image">
          <button @click.stop="clearImage" class="clear-btn">清除</button>
        </div>
      </div>
      <div class="modal-actions">
        <button @click="uploadFace" class="btn-primary" :disabled="!selectedImage">
          确认注册
        </button>
        <button @click="showFaceUpload = false" class="btn-secondary">
          取消
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePostStore } from '@/stores/post'
import api from '@/api' // 导入 api 用于更新用户信息

const router = useRouter()
const authStore = useAuthStore()
const postStore = usePostStore()

const user = ref(null)
const posts = ref([])
const loading = ref(true)

// 用于编辑昵称的状态
const isEditingNickname = ref(false);
const editableUser = ref({});

const hasFaceInfo = ref(false)
const showFaceUpload = ref(false)
const selectedImage = ref(null)
const fileInput = ref(null)

const fetchUserData = async () => {
  try {
    console.log('开始获取用户信息...');
    user.value = await authStore.getUserInfo();
    console.log('用户信息:', user.value);

    console.log('开始获取用户文章...');
    const res = await postStore.getUserPosts();
    console.log('用户文章:', res);
    posts.value = res.content || [];

    // 检查是否已注册人脸
    await checkFaceInfo();
  } catch (error) {
    console.error('获取数据失败:', error);
    if (error.response?.status === 401) {
      console.log('未授权，跳转到登录页');
      router.push('/login');
    } else if (error.response?.status === 400) {
      console.log('请求参数错误，可能是 token 问题');
      authStore.logout();
      router.push('/login');
    }
  } finally {
    loading.value = false;
  }
};

const startEditingNickname = () => {
  isEditingNickname.value = true;
  editableUser.value = { ...user.value }; // 复制当前用户信息到可编辑对象
};

const cancelEditing = () => {
  isEditingNickname.value = false;
  // editableUser.value = {}; // 重置可编辑对象 (可选)
};

const saveNickname = async () => {
  if (!editableUser.value.nickname || editableUser.value.nickname.trim() === '') {
    alert('昵称不能为空');
    return;
  }
  try {
    // 修改API请求路径
    const response = await api.put(`/api/users/${user.value.id}`, { nickname: editableUser.value.nickname });
    user.value.nickname = response.data.nickname; // 更新本地用户数据的昵称
    alert('昵称更新成功！');
    cancelEditing();
  } catch (error) {
    alert(error.response?.data?.message || '昵称更新失败');
    console.error('昵称更新失败:', error);
  }
};

const confirmDelete = async (post) => {
  if (confirm(`确定要删除文章 "${post.title}" 吗？`)) {
    try {
      await postStore.deletePost(post.id);
      posts.value = posts.value.filter(p => p.id !== post.id);
      alert('文章删除成功！');
    } catch (error) {
      alert('删除失败：' + (error.response?.data?.message || '未知错误'));
    }
  }
};

// 检查是否已注册人脸
const checkFaceInfo = async () => {
  try {
    const response = await api.get(`/api/face/info/${user.value.id}`)
    hasFaceInfo.value = response.data // 直接使用返回的布尔值
    console.log('人脸信息状态:', hasFaceInfo.value)
  } catch (error) {
    console.error('获取人脸信息失败:', error)
    hasFaceInfo.value = false
  }
}

const registerFace = () => {
  showFaceUpload.value = true
}

const reRegisterFace = () => {
  if (confirm('重新注册人脸将覆盖原有的人脸信息，是否继续？')) {
    showFaceUpload.value = true
  }
}

const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    handleImageFile(file)
  }
}

const handleImageFile = (file) => {
  if (!file.type.startsWith('image/')) {
    alert('请选择图片文件')
    return
  }
  
  const reader = new FileReader()
  reader.onload = (e) => {
    selectedImage.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const clearImage = () => {
  selectedImage.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const uploadFace = async () => {
  if (!selectedImage.value) {
    alert('请先选择图片')
    return
  }

  try {
    // 将 base64 图片转换为 Blob
    const response = await fetch(selectedImage.value)
    const blob = await response.blob()
    
    // 创建 FormData
    const formData = new FormData()
    formData.append('image', blob, 'face.jpg')
    formData.append('userId', user.value.id.toString()) // 确保用户ID是字符串类型

    console.log('发送人脸注册请求:', {
      userId: user.value.id,
      hasImage: !!blob
    })

    // 发送请求
    const result = await api.post('/api/face/register', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    console.log('人脸注册响应:', result.data)

    alert('人脸注册成功！')
    hasFaceInfo.value = true
    showFaceUpload.value = false
    selectedImage.value = null
  } catch (error) {
    console.error('人脸注册失败:', error)
    console.error('错误详情:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })
    alert('人脸注册失败：' + (error.response?.data?.message || error.response?.data?.error || '未知错误'))
  }
}

onMounted(() => {
  fetchUserData(); // 初次加载时获取用户数据
})
</script>

<style scoped>
.profile-container {
  max-width: 800px;
  margin: 2rem auto;
  padding: 0 1rem;
}

.profile-card {
  background: var(--card-background);
  border-radius: 12px;
  padding: 2rem;
  box-shadow: var(--shadow);
}

.profile-card h1 {
  color: var(--primary-color);
  margin-bottom: 2rem;
  font-size: 1.8rem;
}

.profile-info {
  margin-bottom: 3rem;
}

.info-item {
  margin-bottom: 1rem;
  display: flex;
  gap: 1rem;
}

.label {
  color: var(--text-color-light);
  min-width: 100px;
}

.value {
  color: var(--text-color);
}

.my-posts h2 {
  color: var(--text-color);
  margin-bottom: 1.5rem;
  font-size: 1.4rem;
}

.no-posts {
  text-align: center;
  color: var(--text-color-light);
  padding: 2rem;
}

.post-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.post-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background: var(--background-color);
  border-radius: 8px;
}

.post-title {
  color: var(--text-color);
  text-decoration: none;
  font-size: 1.1rem;
}

.post-title:hover {
  color: var(--primary-color);
}

.post-actions {
  display: flex;
  gap: 0.5rem;
}

.edit-btn,
.delete-btn {
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s;
  text-decoration: none;
}

.edit-btn {
  background: var(--primary-color);
  color: white;
}

.edit-btn:hover {
  background: #1565c0;
}

.delete-btn {
  background: #dc3545;
  color: white;
  border: none;
}

.delete-btn:hover {
  background: #c82333;
}

.loading, .error {
  text-align: center;
  padding: 2rem;
  color: var(--text-color-light);
}

.error {
  color: #dc3545;
}

/* 添加一些编辑状态下的样式 */
.info-item input[type="text"] {
  padding: 0.5rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  margin-right: 10px;
}

.info-item button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-left: 5px;
}

.info-item button:first-of-type {
  background-color: #1976d2;
  color: white;
}

.info-item button:last-of-type {
  background-color: #ccc;
  color: #333;
}

.face-upload-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.face-upload-content {
  background: var(--card-background);
  border-radius: 12px;
  padding: 24px;
  width: 90%;
  max-width: 400px;
}

.face-upload-content h2 {
  color: var(--primary-color);
  margin-bottom: 20px;
  text-align: center;
}

.face-upload-area {
  border: 2px dashed var(--border-color);
  border-radius: 8px;
  padding: 32px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 20px;
}

.face-upload-area:hover {
  border-color: var(--primary-color);
}

.upload-placeholder {
  color: var(--text-color-light);
}

.upload-placeholder i {
  font-size: 2rem;
  margin-bottom: 8px;
}

.preview-container {
  position: relative;
  max-width: 200px;
  margin: 0 auto;
}

.preview-image {
  width: 100%;
  height: auto;
  border-radius: 4px;
}

.clear-btn {
  position: absolute;
  top: -8px;
  right: -8px;
  background: #dc3545;
  color: white;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
}

.clear-btn:hover {
  background: #c82333;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.btn-primary,
.btn-secondary {
  padding: 8px 24px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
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
  background: #f8f9fa;
  color: #333;
  border: 1px solid #ddd;
}

.btn-secondary:hover {
  background: #e9ecef;
}
</style> 