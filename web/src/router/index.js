import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '@/utils/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: '/dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '首页', icon: 'HomeFilled' }
      },
      {
        path: '/agents',
        name: 'Agents',
        component: () => import('@/views/agent/Index.vue'),
        meta: { title: 'Agent管理', icon: 'Monitor' }
      },
      {
        path: '/agents/:id',
        name: 'AgentDetail',
        component: () => import('@/views/agent/Detail.vue'),
        meta: { title: 'Agent详情', hidden: true }
      },
      {
        path: '/baselines',
        name: 'Baselines',
        component: () => import('@/views/baseline/Index.vue'),
        meta: { title: '基线管理', icon: 'Shield' }
      },
      {
        path: '/alerts',
        name: 'Alerts',
        component: () => import('@/views/alert/Index.vue'),
        meta: { title: '告警管理', icon: 'Warning' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/404.vue'),
    meta: { title: '404' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = getToken()

  if (to.meta.requiresAuth && !token) {
    // 需要登录但未登录，跳转到登录页
    next('/login')
  } else if (to.path === '/login' && token) {
    // 已登录用户访问登录页，跳转到首页
    next('/')
  } else {
    next()
  }
})

export default router
