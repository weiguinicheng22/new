import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const menuOrder = ['/dashboard', '/news', '/category', '/comment', '/user', '/role', '/audit']
const permMap = {
  '/dashboard': 'system',
  '/news': 'news:page',
  '/category': 'category:page',
  '/comment': 'comment:page',
  '/user': 'user:page',
  '/role': 'role:page',
  '/audit': 'audit:page'
}

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/components/layout/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '仪表盘', icon: 'Odometer', permission: 'system' }
      },
      {
        path: 'news',
        name: 'NewsList',
        component: () => import('@/views/news/index.vue'),
        meta: { title: '新闻管理', icon: 'Document', permission: 'news:page' }
      },
      {
        path: 'news/create',
        name: 'NewsCreate',
        component: () => import('@/views/news/create.vue'),
        meta: { title: '创建新闻', icon: 'Edit', permission: 'news:create', hidden: true }
      },
      {
        path: 'news/:id/edit',
        name: 'NewsEdit',
        component: () => import('@/views/news/create.vue'),
        meta: { title: '编辑新闻', icon: 'Edit', permission: 'news:update', hidden: true }
      },
      {
        path: 'news/:id',
        name: 'NewsDetail',
        component: () => import('@/views/news/detail.vue'),
        meta: { title: '新闻详情', icon: 'View', permission: 'news:page', hidden: true }
      },
      {
        path: 'category',
        name: 'Category',
        component: () => import('@/views/category/index.vue'),
        meta: { title: '分类管理', icon: 'Grid', permission: 'category:page' }
      },
      {
        path: 'user',
        name: 'User',
        component: () => import('@/views/user/index.vue'),
        meta: { title: '用户管理', icon: 'User', permission: 'user:page' }
      },
      {
        path: 'role',
        name: 'Role',
        component: () => import('@/views/role/index.vue'),
        meta: { title: '角色管理', icon: 'Lock', permission: 'role:page' }
      },
      {
        path: 'comment',
        name: 'Comment',
        component: () => import('@/views/comment/index.vue'),
        meta: { title: '评论管理', icon: 'ChatLineSquare', permission: 'comment:page' }
      },
      {
        path: 'audit',
        name: 'Audit',
        component: () => import('@/views/audit/index.vue'),
        meta: { title: '操作日志', icon: 'DocumentChecked', permission: 'audit:page' }
      }
    ]
  },
  {
    path: '/403',
    name: 'Forbidden',
    component: () => import('@/views/error/403.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { requiresAuth: false }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()

  function getFirstAccessibleRoute() {
    for (const path of menuOrder) {
      if (userStore.hasPermission(permMap[path])) return path
    }
    return ''
  }

  if (to.path === '/login') {
    if (userStore.isLoggedIn) {
      const route = getFirstAccessibleRoute()
      return next(route || '/')
    }
    return next()
  }

  if (!userStore.isLoggedIn) {
    return next('/login')
  }

  // 用户尝试访问 / 或 /dashboard 但没有权限，跳到第一个可访问页面
  if ((to.path === '/' || to.path === '/dashboard') && !userStore.hasPermission('system')) {
    const route = getFirstAccessibleRoute()
    return next(route || '/403')
  }

  if (to.meta.permission && !userStore.hasPermission(to.meta.permission)) {
    return next('/403')
  }

  next()
})

export default router
