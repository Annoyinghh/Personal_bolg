import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import MainLayout from '@/layouts/MainLayout.vue'
import Home from '@/views/Home.vue'
import Articles from '@/views/Articles.vue'
import WriteArticle from '@/views/WriteArticle.vue'
import EditArticle from '@/views/EditArticle.vue'
import Profile from '@/views/Profile.vue'
import ArticleDetail from '@/views/ArticleDetail.vue'

const routes = [
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'Home',
        component: Home,
        meta: { requiresAuth: true }
      },
      {
        path: 'articles',
        name: 'Articles',
        component: Articles,
        meta: { requiresAuth: true }
      },
      {
        path: 'write',
        name: 'WriteArticle',
        component: WriteArticle,
        meta: { requiresAuth: true }
      },
      {
        path: 'edit/:id',
        name: 'EditArticle',
        component: EditArticle,
        meta: { requiresAuth: true }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: Profile,
        meta: { requiresAuth: true }
      },
      {
        path: 'articles/:id',
        name: 'ArticleDetail',
        component: ArticleDetail,
        meta: { requiresAuth: true }
      }
    ]
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Login.vue'),
    meta: { guest: true }
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/Register.vue'),
    meta: { guest: true }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 全局路由守卫
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  // 检查路由是否需要认证
  if (to.matched.some(record => record.meta.requiresAuth)) {
    // 如果需要认证但用户未登录，重定向到登录页面
    if (!authStore.isAuthenticated) {
      next({
        path: '/login',
        query: { redirect: to.fullPath } // 保存原始目标路径
      })
    } else {
      next() // 已登录，允许访问
    }
  } else {
    next() // 不需要认证的路由直接放行
  }
})

export default router 