import { createRouter, createWebHashHistory } from 'vue-router'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: () => import('../views/Dashboard.vue'),
    },
    {
      path: '/sources',
      name: 'sources',
      component: () => import('../views/SourceList.vue'),
    },
    {
      path: '/sources/:id',
      name: 'source-detail',
      component: () => import('../views/SourceDetail.vue'),
    },
    {
      path: '/generate',
      name: 'generate-v3',
      component: () => import('../views/GenerateV3.vue'),
    },
    {
      path: '/compare/:id',
      name: 'compare',
      component: () => import('../views/ContentCompare.vue'),
    },
    {
      path: '/settings',
      name: 'settings',
      component: () => import('../views/Settings.vue'),
    },
  ],
})

export default router
