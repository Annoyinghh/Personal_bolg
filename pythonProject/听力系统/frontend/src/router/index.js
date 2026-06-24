import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    children: [
      { path: '', name: 'Home', component: () => import('../views/Home.vue') },
      { path: 'practice', name: 'Practice', component: () => import('../views/Practice.vue'), meta: { requiresAuth: true } },
      { path: 'dictation', name: 'Dictation', component: () => import('../views/Dictation.vue'), meta: { requiresAuth: true } },
      { path: 'choice', name: 'Choice', component: () => import('../views/Choice.vue'), meta: { requiresAuth: true } },
      { path: 'wordbooks', name: 'WordBooks', component: () => import('../views/WordBooks.vue') },
      { path: 'wordbooks/:id', name: 'WordBookDetail', component: () => import('../views/WordBookDetail.vue') },
      { path: 'stats', name: 'Stats', component: () => import('../views/Stats.vue'), meta: { requiresAuth: true } },
      { path: 'leaderboard', name: 'Leaderboard', component: () => import('../views/Leaderboard.vue') },
      { path: 'groups', name: 'Groups', component: () => import('../views/Groups.vue') },
      { path: 'groups/:id', name: 'GroupDetail', component: () => import('../views/GroupDetail.vue'), meta: { requiresAuth: true } },
      { path: 'profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { requiresAuth: true } },
      { path: 'wrong-words', name: 'WrongWords', component: () => import('../views/WrongWords.vue'), meta: { requiresAuth: true } },
    ]
  },
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
  { path: '/register', name: 'Register', component: () => import('../views/Register.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth && !authStore.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})

export default router
