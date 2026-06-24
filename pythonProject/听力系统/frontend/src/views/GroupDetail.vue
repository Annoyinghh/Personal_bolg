<template>
  <div class="page-container">
    <!-- 小组信息 -->
    <div class="card group-header">
      <div class="group-info">
        <div class="group-avatar">{{ group.name?.[0] }}</div>
        <div class="info">
          <h2>{{ group.name }}</h2>
          <p>{{ group.description || '暂无描述' }}</p>
          <div class="meta">
            <span>{{ members.length }} / {{ group.max_members }} 人</span>
            <el-tag v-if="group.is_public">公开</el-tag>
            <el-tag v-else type="info">私密</el-tag>
          </div>
        </div>
      </div>
      <div class="actions">
        <el-button type="primary" @click="joinGroup" v-if="!isMember">加入小组</el-button>
        <el-button type="danger" @click="leaveGroup" v-else-if="myRole !== 'owner'">退出小组</el-button>
      </div>
    </div>
    
    <el-row :gutter="20">
      <!-- 成员排行 -->
      <el-col :span="8">
        <div class="card">
          <h3 class="card-title">成员排行</h3>
          <div class="member-list">
            <div v-for="(member, index) in leaderboard" :key="member.user_id" class="member-item">
              <span class="rank" :class="{ 'top': index < 3 }">{{ index + 1 }}</span>
              <el-avatar :size="32">{{ member.username?.[0] }}</el-avatar>
              <span class="name">{{ member.username }}</span>
              <el-tag size="small" v-if="member.role === 'owner'">群主</el-tag>
              <span class="words">{{ member.words_learned }} 词</span>
            </div>
          </div>
        </div>
      </el-col>
      
      <!-- 讨论区 -->
      <el-col :span="16">
        <div class="card chat-card">
          <h3 class="card-title">讨论区</h3>
          <div class="messages-container" ref="messagesContainer">
            <div v-for="msg in messages" :key="msg.id" class="message-item">
              <el-avatar :size="36">{{ msg.username?.[0] }}</el-avatar>
              <div class="message-content">
                <div class="message-header">
                  <span class="username">{{ msg.username }}</span>
                  <span class="time">{{ formatTime(msg.created_at) }}</span>
                </div>
                <div class="message-text">{{ msg.content }}</div>
              </div>
            </div>
            <el-empty v-if="messages.length === 0" description="暂无消息" />
          </div>
          
          <div class="message-input" v-if="isMember">
            <el-input 
              v-model="newMessage" 
              placeholder="发送消息..." 
              @keyup.enter="sendMessage"
            />
            <el-button type="primary" @click="sendMessage" :disabled="!newMessage.trim()">
              发送
            </el-button>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const route = useRoute()
const groupId = route.params.id

const group = ref({})
const members = ref([])
const leaderboard = ref([])
const messages = ref([])
const newMessage = ref('')
const messagesContainer = ref()

const isMember = computed(() => members.value.some(m => m.is_current_user))
const myRole = computed(() => {
  const me = members.value.find(m => m.is_current_user)
  return me?.role
})

onMounted(async () => {
  await Promise.all([
    fetchGroup(),
    fetchMembers(),
    fetchLeaderboard(),
    fetchMessages()
  ])
})

async function fetchGroup() {
  try {
    const res = await api.get(`/api/groups/${groupId}`)
    group.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function fetchMembers() {
  try {
    const res = await api.get(`/api/groups/${groupId}/members`)
    members.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function fetchLeaderboard() {
  try {
    const res = await api.get(`/api/groups/${groupId}/leaderboard`)
    leaderboard.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function fetchMessages() {
  try {
    const res = await api.get(`/api/groups/${groupId}/messages`)
    messages.value = res.data.reverse()
    nextTick(() => {
      if (messagesContainer.value) {
        messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
      }
    })
  } catch (e) {
    console.error(e)
  }
}

async function joinGroup() {
  try {
    await api.post(`/api/groups/${groupId}/join`)
    ElMessage.success('加入成功')
    fetchMembers()
  } catch (e) {
    console.error(e)
  }
}

async function leaveGroup() {
  try {
    await api.post(`/api/groups/${groupId}/leave`)
    ElMessage.success('已退出小组')
    fetchMembers()
  } catch (e) {
    console.error(e)
  }
}

async function sendMessage() {
  if (!newMessage.value.trim()) return
  
  try {
    await api.post(`/api/groups/${groupId}/messages`, {
      content: newMessage.value
    })
    newMessage.value = ''
    fetchMessages()
  } catch (e) {
    console.error(e)
  }
}

function formatTime(time) {
  return dayjs(time).format('MM-DD HH:mm')
}
</script>

<style scoped lang="scss">
.group-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  .group-info {
    display: flex;
    gap: 20px;
    
    .group-avatar {
      width: 80px;
      height: 80px;
      border-radius: 12px;
      background: var(--primary-color);
      color: #fff;
      font-size: 32px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    
    .info {
      h2 {
        margin-bottom: 8px;
      }
      
      p {
        color: #666;
        margin-bottom: 8px;
      }
      
      .meta {
        display: flex;
        gap: 12px;
        align-items: center;
        color: #999;
        font-size: 14px;
      }
    }
  }
}

.member-list {
  .member-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid #eee;
    
    &:last-child {
      border-bottom: none;
    }
    
    .rank {
      width: 24px;
      font-weight: bold;
      color: #999;
      
      &.top {
        color: var(--primary-color);
      }
    }
    
    .name {
      flex: 1;
    }
    
    .words {
      color: #666;
      font-size: 14px;
    }
  }
}

.chat-card {
  display: flex;
  flex-direction: column;
  height: 500px;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 16px;
}

.message-item {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  
  .message-content {
    flex: 1;
    
    .message-header {
      display: flex;
      gap: 12px;
      margin-bottom: 4px;
      
      .username {
        font-weight: 500;
      }
      
      .time {
        color: #999;
        font-size: 12px;
      }
    }
    
    .message-text {
      background: #fff;
      padding: 10px 14px;
      border-radius: 8px;
      display: inline-block;
    }
  }
}

.message-input {
  display: flex;
  gap: 12px;
  
  .el-input {
    flex: 1;
  }
}
</style>
