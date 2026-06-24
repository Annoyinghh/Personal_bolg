<template>
  <el-container class="layout-container">
    <el-header class="header">
      <div class="logo" @click="$router.push('/')">
        <el-icon><Headset /></el-icon>
        <span>听力练习系统</span>
      </div>
      
      <el-menu mode="horizontal" :ellipsis="false" router>
        <el-menu-item index="/">首页</el-menu-item>
        <el-sub-menu index="practice">
          <template #title>练习模式</template>
          <el-menu-item index="/practice">听力练习</el-menu-item>
          <el-menu-item index="/dictation">听写模式</el-menu-item>
          <el-menu-item index="/choice">选择题</el-menu-item>
        </el-sub-menu>
        <el-menu-item index="/wordbooks">词库</el-menu-item>
        <el-menu-item index="/leaderboard">排行榜</el-menu-item>
        <el-menu-item index="/groups">学习小组</el-menu-item>
      </el-menu>
      
      <div class="user-area">
        <template v-if="authStore.isLoggedIn">
          <el-dropdown @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32">{{ authStore.user?.username?.[0] }}</el-avatar>
              <span>{{ authStore.user?.username }}</span>
              <span class="level">Lv.{{ authStore.user?.level }}</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="stats">学习统计</el-dropdown-item>
                <el-dropdown-item command="wrong">错题本</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button type="primary" @click="$router.push('/login')">登录</el-button>
          <el-button @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </el-header>
    
    <el-main class="main-content">
      <router-view />
    </el-main>
    
    <el-footer class="footer">
      <p>© 2024 听力练习系统 - 让学习更高效</p>
    </el-footer>
  </el-container>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

onMounted(() => {
  authStore.fetchUser()
})

function handleCommand(command) {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'stats':
      router.push('/stats')
      break
    case 'wrong':
      router.push('/wrong-words')
      break
    case 'logout':
      authStore.logout()
      router.push('/')
      break
  }
}
</script>

<style scoped lang="scss">
.layout-container {
  min-height: 100vh;
}

.header {
  display: flex;
  align-items: center;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 0 20px;
  
  .logo {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 20px;
    font-weight: bold;
    color: var(--primary-color);
    cursor: pointer;
    margin-right: 40px;
  }
  
  .el-menu {
    flex: 1;
    border-bottom: none;
  }
  
  .user-area {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      
      .level {
        font-size: 12px;
        color: var(--primary-color);
        background: rgba(64, 158, 255, 0.1);
        padding: 2px 6px;
        border-radius: 4px;
      }
    }
  }
}

.main-content {
  background: var(--bg-color);
  padding: 20px;
}

.footer {
  text-align: center;
  color: #999;
  font-size: 14px;
}
</style>
