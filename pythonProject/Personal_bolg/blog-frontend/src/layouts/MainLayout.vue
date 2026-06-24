<template>
  <div class="layout-container">
    <!-- 左侧导航栏 -->
    <div class="sidebar">
      <div class="logo">
        <h1>薛梓炫博客</h1>
      </div>
      <nav class="nav-menu">
        <div class="nav-item" :class="{ active: currentRoute === '/' }" @click="navigate('/')">
          <i class="fas fa-home"></i>
          <span>首页</span>
        </div>
        <div class="nav-item" :class="{ active: currentRoute === '/articles' }" @click="navigate('/articles')">
          <i class="fas fa-book"></i>
          <span>文章列表</span>
        </div>
        <div class="nav-item" :class="{ active: currentRoute === '/write' }" @click="navigate('/write')">
          <i class="fas fa-pen"></i>
          <span>写文章</span>
        </div>
        <div class="nav-item" :class="{ active: currentRoute === '/profile' }" @click="navigate('/profile')">
          <i class="fas fa-user"></i>
          <span>个人中心</span>
        </div>
      </nav>
    </div>

    <!-- 主内容区域 -->
    <div class="main-content">
      <router-view></router-view>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

const currentRoute = computed(() => route.path)

const navigate = (path) => {
  router.push(path)
}
</script>

<style scoped>
.layout-container {
  display: flex;
  min-height: 100vh;
  background: #f4f6fa;
}

.sidebar {
  width: 240px;
  background: #fff;
  box-shadow: 2px 0 8px rgba(0,0,0,0.05);
  padding: 24px 0;
  position: fixed;
  height: 100vh;
  left: 0;
  top: 0;
}

.logo {
  padding: 0 24px;
  margin-bottom: 32px;
}

.logo h1 {
  font-size: 1.4rem;
  color: #1976d2;
  margin: 0;
}

.nav-menu {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 12px 24px;
  cursor: pointer;
  transition: all 0.3s;
  color: #666;
}

.nav-item i {
  margin-right: 12px;
  width: 20px;
  text-align: center;
}

.nav-item:hover {
  background: #f5f5f5;
  color: #1976d2;
}

.nav-item.active {
  background: #e3f2fd;
  color: #1976d2;
  border-right: 3px solid #1976d2;
}

.main-content {
  flex: 1;
  margin-left: 240px;
  padding: 24px;
}

@media (max-width: 768px) {
  .sidebar {
    width: 64px;
  }
  
  .logo h1 {
    display: none;
  }
  
  .nav-item span {
    display: none;
  }
  
  .nav-item i {
    margin-right: 0;
  }
  
  .main-content {
    margin-left: 64px;
  }
}
</style> 