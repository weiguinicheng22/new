import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'

vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  getCurrentUser: vi.fn(),
  logout: vi.fn(),
}))

describe('User Store — Extended', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('isLoggedIn returns false when no token', async () => {
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    expect(store.isLoggedIn).toBe(false)
  })

  it('isLoggedIn returns true when token present', async () => {
    localStorage.setItem('token', 'test-token')
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    expect(store.isLoggedIn).toBe(true)
  })

  it('hasPermission works for super_admin role', async () => {
    localStorage.setItem('userInfo', JSON.stringify({
      roles: ['super_admin'],
      permissions: []
    }))
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    expect(store.hasPermission('any:perm')).toBe(true)
  })

  it('hasPermission checks exact permission', async () => {
    localStorage.setItem('userInfo', JSON.stringify({
      roles: ['editor'],
      permissions: ['news:create', 'news:update']
    }))
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    expect(store.hasPermission('news:create')).toBe(true)
    expect(store.hasPermission('news:delete')).toBe(false)
  })

  it('logout clears token and user data', async () => {
    localStorage.setItem('token', 'test')
    localStorage.setItem('refreshToken', 'refresh')
    localStorage.setItem('userInfo', JSON.stringify({ username: 'test' }))

    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    store.logout()

    expect(store.token).toBe('')
    expect(store.isLoggedIn).toBe(false)
    expect(localStorage.getItem('token')).toBe('')
  })

  it('hasAnyRole matches against role list', async () => {
    localStorage.setItem('userInfo', JSON.stringify({
      roles: ['editor'],
      permissions: []
    }))
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    expect(store.hasAnyRole(['editor', 'viewer'])).toBe(true)
    expect(store.hasAnyRole(['super_admin', 'viewer'])).toBe(false)
  })

  it('login updates token in localStorage', async () => {
    const { login } = await import('@/api/auth')
    login.mockResolvedValue({
      code: 200,
      data: {
        token: 'new-token',
        refreshToken: 'new-refresh',
        user: { username: 'admin', roles: ['super_admin'], permissions: [] }
      }
    })

    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    await store.login({ username: 'admin', password: 'admin123' })

    expect(store.token).toBe('new-token')
    expect(localStorage.getItem('token')).toBe('new-token')
  })
})
