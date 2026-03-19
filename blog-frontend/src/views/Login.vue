<template>
  <div class="auth-container">
    <div class="auth-card">
      <h1>登录</h1>
      <div class="login-tabs">
        <button 
          :class="['tab-btn', { active: !isFaceLogin }]" 
          @click="isFaceLogin = false"
        >
          密码登录
        </button>
        <button 
          :class="['tab-btn', { active: isFaceLogin }]" 
          @click="isFaceLogin = true"
        >
          人脸登录
        </button>
      </div>

      <!-- 密码登录表单 -->
      <form v-if="!isFaceLogin" @submit.prevent="handleLogin" class="auth-form">
        <div class="form-group">
          <input 
            v-model="username" 
            type="text" 
            placeholder="用户名" 
            required
          >
        </div>
        <div class="form-group">
          <input 
            v-model="password" 
            type="password" 
            placeholder="密码" 
            required
          >
        </div>
        <div v-if="error" class="error-message">
          {{ error }}
        </div>
        <div class="form-actions">
          <button type="submit" class="btn-primary" :disabled="loading">
            {{ loading ? '登录中...' : '登录' }}
          </button>
        </div>
        <div class="auth-links">
          <router-link to="/register">没有账号？立即注册</router-link>
        </div>
      </form>

      <!-- 人脸登录表单 -->
      <div v-else class="face-login">
        <div class="camera-container">
          <video ref="videoElement" class="camera-preview" autoplay playsinline></video>
          <div v-if="!isCameraActive" class="camera-placeholder">
            <i class="fas fa-camera"></i>
            <p>点击开启摄像头</p>
          </div>
        </div>
        <div v-if="error" class="error-message">
          {{ error }}
        </div>
        <div class="form-actions">
          <button 
            v-if="!isCameraActive && !faceFailed"
            @click="startCamera" 
            class="btn-primary"
          >
            开启摄像头
          </button>
          <button 
            v-if="!isCameraActive && faceFailed"
            @click="retryCamera" 
            class="btn-retry"
          >
            重新识别
          </button>
        </div>
        <div class="auth-links">
          <router-link to="/register">没有账号？立即注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/api'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')
const isFaceLogin = ref(false)
const isCameraActive = ref(false)
const faceFailed = ref(false)
const cameraImage = ref(null)
const cameraImageUrl = ref('')
let cameraInterval = null

const handleLogin = async () => {
  loading.value = true
  error.value = ''
  try {
    const success = await authStore.login(username.value, password.value)
    if (success) {
      const redirectPath = route.query.redirect || '/'
      router.push(redirectPath)
    } else {
      error.value = '登录失败，请检查用户名和密码'
    }
  } catch (err) {
    error.value = '登录失败，请检查用户名和密码'
    console.error('登录失败:', err)
  } finally {
    loading.value = false
  }
}

// 开启摄像头
const startCamera = async () => {
  try {
    isCameraActive.value = true
    error.value = ''
    
    // 获取浏览器摄像头
    const stream = await navigator.mediaDevices.getUserMedia({ video: true })
    const videoElement = document.createElement('video')
    videoElement.srcObject = stream
    videoElement.play()
    
    // 开始定时获取摄像头画面并进行人脸识别
    cameraInterval = setInterval(async () => {
      try {
        // 创建 canvas 来捕获视频帧
        const canvas = document.createElement('canvas')
        canvas.width = videoElement.videoWidth
        canvas.height = videoElement.videoHeight
        const ctx = canvas.getContext('2d')
        ctx.drawImage(videoElement, 0, 0)
        
        // 将 canvas 转换为 base64 图片
        const imageData = canvas.toDataURL('image/jpeg')
        cameraImageUrl.value = imageData
        
        // 进行人脸识别
        const formData = new FormData()
        const imageBlob = await fetch(imageData).then(r => r.blob())
        formData.append('image', imageBlob, 'face.jpg')
        
        const recognizeResponse = await api.post('/api/face/verify', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })

        console.log('--- 人脸验证响应 ---');
        console.log('完整响应对象:', recognizeResponse);
        console.log('响应数据 (recognizeResponse.data):', recognizeResponse.data);
        console.log('--- 响应结束 ---');

        const recognizeData = recognizeResponse.data
        if (recognizeData && recognizeData.success === true && recognizeData.user_id) {
          console.log('人脸匹配成功，尝试人脸登录...')
          // 识别成功，直接使用用户ID登录
          const userId = recognizeData.user_id
          console.log('使用userId进行人脸登录:', userId)
          try {
            console.log('发送人脸登录请求 /api/auth/face-login...')
            const loginResponse = await api.post('/api/auth/face-login', { userId })
            console.log('收到人脸登录响应:', loginResponse.data)
            if (loginResponse.data && loginResponse.data.token) {
              console.log('人脸登录成功，设置token并跳转...')
              // 保存token
              await authStore.setToken(loginResponse.data.token)
              console.log('token已设置')
              // 停止摄像头
              stopCamera()
              // 确保token已保存
              if (authStore.isAuthenticated) {
                console.log('authStore.isAuthenticated为true，准备跳转')
                // 跳转到首页
                const redirectPath = route.query.redirect || '/'
                console.log('目标跳转路径:', redirectPath)
                await router.push(redirectPath)
                console.log('登录成功，已执行跳转')
              } else {
                error.value = '登录状态保存失败，请重试'
                console.error('Token未正确保存')
                stopCamera()
              }
              return // 添加return确保后续代码不会执行
            } else {
              console.error('人脸登录响应中没有token或数据格式不正确', loginResponse.data)
              throw new Error('登录响应中没有token')
            }
          } catch (err) {
            console.error('人脸登录失败:', err)
            error.value = `人脸登录失败: ${err.message}`
            stopCamera()
          }
        } else {
          console.log('人脸未匹配，继续检测')
        }
      } catch (err) {
        console.error('人脸识别失败:', err)
        // 停止识别，提示用户
        stopCamera()
        faceFailed.value = true
        error.value = '人脸识别失败，请重试'
      }
    }, 1000) // 每秒检测一次
  } catch (err) {
    console.error('开启摄像头失败:', err)
    error.value = '开启摄像头失败，请重试'
    isCameraActive.value = false
  }
}

// 停止摄像头
const stopCamera = () => {
  if (cameraInterval) {
    clearInterval(cameraInterval)
    cameraInterval = null
  }
  // 停止所有视频轨道
  const videoElement = document.querySelector('video')
  if (videoElement && videoElement.srcObject) {
    const tracks = videoElement.srcObject.getTracks()
    tracks.forEach(track => track.stop())
  }
  if (cameraImageUrl.value) {
    URL.revokeObjectURL(cameraImageUrl.value)
    cameraImageUrl.value = ''
  }
  isCameraActive.value = false
}

// 重新识别
const retryCamera = () => {
  faceFailed.value = false
  error.value = ''
  startCamera()
}

// 切换登录方式时停止摄像头并重置状态
watch(isFaceLogin, (newValue) => {
  if (!newValue) {
    stopCamera()
    faceFailed.value = false
    error.value = ''
  }
})

// 页面可见性变化时重置人脸识别状态（用户切换页面后回来）
const handleVisibilityChange = () => {
  if (document.visibilityState === 'visible' && isFaceLogin.value) {
    stopCamera()
    faceFailed.value = false
    error.value = ''
  }
}

onMounted(() => {
  document.addEventListener('visibilitychange', handleVisibilityChange)
})

onBeforeUnmount(() => {
  document.removeEventListener('visibilitychange', handleVisibilityChange)
})

// 添加 dataURItoBlob 辅助函数
const dataURItoBlob = (dataURI) => {
  const byteString = atob(dataURI.split(',')[1])
  const mimeString = dataURI.split(',')[0].split(':')[1].split(';')[0]
  const ab = new ArrayBuffer(byteString.length)
  const ia = new Uint8Array(ab)
  for (let i = 0; i < byteString.length; i++) {
    ia[i] = byteString.charCodeAt(i)
  }
  return new Blob([ab], { type: mimeString })
}
</script>

<style scoped>
.auth-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--background-color);
  padding: 20px;
}

.auth-card {
  background: var(--card-background);
  border-radius: 12px;
  padding: 32px;
  width: 100%;
  max-width: 400px;
  box-shadow: var(--shadow);
}

.auth-card h1 {
  text-align: center;
  color: var(--primary-color);
  margin-bottom: 24px;
  font-size: 1.8rem;
}

.login-tabs {
  display: flex;
  margin-bottom: 24px;
  border-bottom: 2px solid var(--border-color);
}

.tab-btn {
  flex: 1;
  padding: 12px;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1rem;
  color: var(--text-color-light);
  transition: all 0.3s;
}

.tab-btn.active {
  color: var(--primary-color);
  border-bottom: 2px solid var(--primary-color);
  margin-bottom: -2px;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group input {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.3s;
}

.form-group input:focus {
  border-color: var(--primary-color);
  outline: none;
  box-shadow: 0 0 0 3px rgba(25,118,210,0.1);
}

.error-message {
  color: #d32f2f;
  font-size: 0.9rem;
  text-align: center;
}

.form-actions {
  margin-top: 8px;
}

.btn-primary {
  width: 100%;
  padding: 12px;
  background: var(--primary-color);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary:hover {
  background: #1565c0;
}

.btn-primary:disabled {
  background: #bdbdbd;
  cursor: not-allowed;
}

.auth-links {
  text-align: center;
  margin-top: 16px;
}

.auth-links a {
  color: var(--primary-color);
  text-decoration: none;
}

.auth-links a:hover {
  text-decoration: underline;
}

.face-login {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.camera-container {
  position: relative;
  width: 100%;
  height: 300px;
  background: #000;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 16px;
}

.camera-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.camera-placeholder {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.5);
  color: white;
}

.camera-placeholder i {
  font-size: 2rem;
  margin-bottom: 8px;
}

.btn-retry {
  width: 100%;
  padding: 12px;
  background: #e53935;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-retry:hover {
  background: #c62828;
}
</style> 