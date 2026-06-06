import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, getCurrentUser, logout as logoutApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refreshToken') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const roles = computed(() => userInfo.value?.roles || [])
  const permissions = computed(() => userInfo.value?.permissions || [])

  function hasPermission(perm) {
    if (roles.value.includes('super_admin')) return true
    if (roles.value.includes('editor') && (perm === 'news:publish' || perm === 'news:approve')) return true
    return permissions.value.includes(perm)
  }

  function hasAnyRole(roleList) {
    return roleList.some(r => roles.value.includes(r))
  }

  async function login(credentials) {
    const res = await loginApi(credentials)
    token.value = res.data.token
    refreshToken.value = res.data.refreshToken
    userInfo.value = res.data.user
    localStorage.setItem('token', res.data.token)
    localStorage.setItem('refreshToken', res.data.refreshToken)
    localStorage.setItem('userInfo', JSON.stringify(res.data.user))
    return res
  }

  async function fetchCurrentUser() {
    const res = await getCurrentUser()
    userInfo.value = res.data
    localStorage.setItem('userInfo', JSON.stringify(res.data))
  }

  function logout() {
    logoutApi().catch(() => {})
    token.value = ''
    refreshToken.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('userInfo')
  }

  return {
    token, refreshToken, userInfo, isLoggedIn, roles, permissions,
    hasPermission, hasAnyRole, login, fetchCurrentUser, logout
  }
})
