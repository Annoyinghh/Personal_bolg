<template>
  <div class="page-container">
    <el-row :gutter="20">
      <!-- 个人信息 -->
      <el-col :span="8">
        <div class="card profile-card">
          <div class="avatar-section">
            <el-avatar :size="100">{{ user?.username?.[0] }}</el-avatar>
            <h2>{{ user?.username }}</h2>
            <p class="email">{{ user?.email }}</p>
          </div>
          
          <div class="level-section">
            <div class="level-badge">Lv.{{ user?.level }}</div>
            <el-progress 
              :percentage="expPercentage" 
              :stroke-width="10"
              :show-text="false"
            />
            <p class="exp-text">{{ user?.experience }} / {{ user?.level * 100 }} EXP</p>
          </div>
          
          <div class="bio-section">
            <h4>个人简介</h4>
            <p v-if="!editing">{{ user?.bio || '这个人很懒，什么都没写~' }}</p>
            <el-input 
              v-else 
              v-model="editForm.bio" 
              type="textarea" 
              rows="3"
              placeholder="写点什么介绍自己吧"
            />
          </div>
          
          <div class="actions">
            <el-button v-if="!editing" @click="editing = true">编辑资料</el-button>
            <template v-else>
              <el-button @click="cancelEdit">取消</el-button>
              <el-button type="primary" @click="saveProfile">保存</el-button>
            </template>
          </div>
        </div>
      </el-col>
      
      <!-- 学习数据 -->
      <el-col :span="16">
        <div class="card">
          <h3 class="card-title">学习数据</h3>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-value">{{ user?.total_words }}</div>
              <div class="stat-label">已学单词</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ formatTime(user?.total_time) }}</div>
              <div class="stat-label">学习时长</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ user?.accuracy_rate }}%</div>
              <div class="stat-label">正确率</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ user?.streak_days }}</div>
              <div class="stat-label">连续学习</div>
            </div>
          </div>
        </div>
        
        <!-- 成就徽章 -->
        <div class="card">
          <h3 class="card-title">成就徽章</h3>
          <div class="badges-grid">
            <div :class="['badge', { unlocked: user?.total_words >= 100 }]">
              <span class="badge-icon">🌱</span>
              <span class="badge-name">初学者</span>
              <span class="badge-desc">学习100个单词</span>
            </div>
            <div :class="['badge', { unlocked: user?.total_words >= 500 }]">
              <span class="badge-icon">🌿</span>
              <span class="badge-name">进阶学习者</span>
              <span class="badge-desc">学习500个单词</span>
            </div>
            <div :class="['badge', { unlocked: user?.total_words >= 1000 }]">
              <span class="badge-icon">🌳</span>
              <span class="badge-name">词汇达人</span>
              <span class="badge-desc">学习1000个单词</span>
            </div>
            <div :class="['badge', { unlocked: user?.streak_days >= 7 }]">
              <span class="badge-icon">🔥</span>
              <span class="badge-name">坚持一周</span>
              <span class="badge-desc">连续学习7天</span>
            </div>
            <div :class="['badge', { unlocked: user?.streak_days >= 30 }]">
              <span class="badge-icon">💪</span>
              <span class="badge-name">坚持一月</span>
              <span class="badge-desc">连续学习30天</span>
            </div>
            <div :class="['badge', { unlocked: user?.accuracy_rate >= 90 }]">
              <span class="badge-icon">🎯</span>
              <span class="badge-name">精准射手</span>
              <span class="badge-desc">正确率达到90%</span>
            </div>
          </div>
        </div>
        
        <!-- 最近学习 -->
        <div class="card">
          <h3 class="card-title">最近学习记录</h3>
          <el-table :data="recentSessions" stripe>
            <el-table-column prop="started_at" label="时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.started_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="mode" label="模式" width="100">
              <template #default="{ row }">
                {{ getModeLabel(row.mode) }}
              </template>
            </el-table-column>
            <el-table-column prop="total_words" label="单词数" width="100" />
            <el-table-column prop="accuracy" label="正确率">
              <template #default="{ row }">
                <el-progress 
                  :percentage="row.accuracy" 
                  :color="getAccuracyColor(row.accuracy)"
                />
              </template>
            </el-table-column>
            <el-table-column prop="duration" label="时长" width="100">
              <template #default="{ row }">
                {{ formatDuration(row.duration) }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import api from '../api'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const authStore = useAuthStore()
const user = computed(() => authStore.user)
const editing = ref(false)
const recentSessions = ref([])

const editForm = reactive({
  bio: ''
})

const expPercentage = computed(() => {
  if (!user.value) return 0
  return (user.value.experience / (user.value.level * 100)) * 100
})

onMounted(async () => {
  await authStore.fetchUser()
  editForm.bio = user.value?.bio || ''
})

function cancelEdit() {
  editing.value = false
  editForm.bio = user.value?.bio || ''
}

async function saveProfile() {
  try {
    await api.put('/api/auth/me', { bio: editForm.bio })
    await authStore.fetchUser()
    editing.value = false
    ElMessage.success('保存成功')
  } catch (e) {
    console.error(e)
  }
}

function formatTime(seconds) {
  if (!seconds) return '0分钟'
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  if (hours > 0) return `${hours}小时${minutes}分钟`
  return `${minutes}分钟`
}

function formatDate(date) {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

function formatDuration(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

function getModeLabel(mode) {
  const labels = {
    listen: '听力',
    dictation: '听写',
    choice: '选择题',
    spelling: '拼写'
  }
  return labels[mode] || mode
}

function getAccuracyColor(accuracy) {
  if (accuracy >= 80) return '#67c23a'
  if (accuracy >= 60) return '#e6a23c'
  return '#f56c6c'
}
</script>

<style scoped lang="scss">
.profile-card {
  text-align: center;
  
  .avatar-section {
    margin-bottom: 20px;
    
    h2 {
      margin-top: 16px;
      margin-bottom: 4px;
    }
    
    .email {
      color: #999;
      font-size: 14px;
    }
  }
  
  .level-section {
    margin-bottom: 20px;
    
    .level-badge {
      display: inline-block;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: #fff;
      padding: 4px 16px;
      border-radius: 20px;
      font-weight: bold;
      margin-bottom: 12px;
    }
    
    .exp-text {
      font-size: 12px;
      color: #999;
      margin-top: 8px;
    }
  }
  
  .bio-section {
    text-align: left;
    margin-bottom: 20px;
    
    h4 {
      margin-bottom: 8px;
    }
    
    p {
      color: #666;
      font-size: 14px;
    }
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  
  .stat-item {
    text-align: center;
    padding: 20px;
    background: #f5f7fa;
    border-radius: 8px;
    
    .stat-value {
      font-size: 28px;
      font-weight: bold;
      color: var(--primary-color);
    }
    
    .stat-label {
      font-size: 14px;
      color: #666;
      margin-top: 8px;
    }
  }
}

.badges-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  
  .badge {
    text-align: center;
    padding: 20px;
    border: 2px solid #eee;
    border-radius: 12px;
    opacity: 0.5;
    filter: grayscale(1);
    transition: all 0.3s;
    
    &.unlocked {
      opacity: 1;
      filter: none;
      border-color: var(--primary-color);
      background: rgba(64, 158, 255, 0.05);
    }
    
    .badge-icon {
      font-size: 32px;
      display: block;
      margin-bottom: 8px;
    }
    
    .badge-name {
      display: block;
      font-weight: 600;
      margin-bottom: 4px;
    }
    
    .badge-desc {
      font-size: 12px;
      color: #999;
    }
  }
}
</style>
