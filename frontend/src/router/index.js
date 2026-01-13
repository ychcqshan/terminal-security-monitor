import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue')
  },
  {
    path: '/terminals',
    name: 'Terminals',
    component: () => import('@/views/Terminals.vue')
  },
  {
    path: '/terminals/:agentId',
    name: 'TerminalDetail',
    component: () => import('@/views/TerminalDetail.vue')
  },
  {
    path: '/network',
    name: 'Network',
    component: () => import('@/views/Network.vue')
  },
  {
    path: '/security',
    name: 'Security',
    component: () => import('@/views/Security.vue')
  },
  {
    path: '/alerts',
    name: 'Alerts',
    component: () => import('@/views/Alerts.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
