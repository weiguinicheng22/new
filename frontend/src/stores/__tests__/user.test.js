import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useUserStore } from '../user'

const localStorageMock = (() => {
  let store = {}
  return {
    getItem: (key) => store[key] || null,
    setItem: (key, value) => { store[key] = value },
    removeItem: (key) => { delete store[key] },
    clear: () => { store = {} }
  }
})()
Object.defineProperty(global, 'localStorage', { value: localStorageMock })

vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  getCurrentUser: vi.fn(),
  logout: vi.fn(() => Promise.resolve())
}))

describe('useUserStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('should initialize with empty state', () => {
    const store = useUserStore()
    expect(store.token).toBe('')
    expect(store.userInfo).toBeNull()
    expect(store.isLoggedIn).toBe(false)
  })

  it('should login and set token', async () => {
    const { login } = await import('@/api/auth')
    login.mockResolvedValue({
      data: {
        token: 'test_token',
        refreshToken: 'test_refresh',
        expire: 7200000,
        user: {
          id: 1, username: 'admin', nickname: 'Admin',
          roles: ['super_admin'], permissions: ['news:create']
        }
      }
    })

    const store = useUserStore()
    await store.login({ username: 'admin', password: 'admin123' })

    expect(store.token).toBe('test_token')
    expect(store.refreshToken).toBe('test_refresh')
    expect(store.userInfo.username).toBe('admin')
    expect(store.isLoggedIn).toBe(true)
  })

  it('should persist to localStorage on login', async () => {
    const { login } = await import('@/api/auth')
    login.mockResolvedValue({
      data: {
        token: 'persist_token',
        refreshToken: 'persist_refresh',
        user: { id: 1, username: 'admin', roles: [], permissions: [] }
      }
    })

    const store = useUserStore()
    await store.login({ username: 'admin', password: 'admin123' })

    expect(localStorage.getItem('token')).toBe('persist_token')
    expect(localStorage.getItem('refreshToken')).toBe('persist_refresh')
  })

  it('should logout and clear state', () => {
    const store = useUserStore()
    store.token = 'some_token'
    store.userInfo = { id: 1, username: 'admin' }

    store.logout()

    expect(store.token).toBe('')
    expect(store.userInfo).toBeNull()
    expect(store.isLoggedIn).toBe(false)
    expect(localStorage.getItem('token')).toBeNull()
  })

  it('hasPermission should check permissions list', () => {
    const store = useUserStore()
    store.userInfo = { permissions: ['news:create', 'news:edit'], roles: [] }

    expect(store.hasPermission('news:create')).toBe(true)
    expect(store.hasPermission('user:delete')).toBe(false)
  })

  it('super_admin should have all permissions', () => {
    const store = useUserStore()
    store.userInfo = { permissions: [], roles: ['super_admin'] }

    expect(store.hasPermission('anything')).toBe(true)
  })

  it('hasAnyRole should check role membership', () => {
    const store = useUserStore()
    store.userInfo = { roles: ['super_admin', 'editor'] }

    expect(store.hasAnyRole(['editor'])).toBe(true)
    expect(store.hasAnyRole(['viewer'])).toBe(false)
  })

  it('should fetch current user', async () => {
    const { getCurrentUser } = await import('@/api/auth')
    getCurrentUser.mockResolvedValue({
      data: { id: 1, username: 'admin', nickname: 'Admin', roles: ['super_admin'], permissions: ['news:create'] }
    })

    const store = useUserStore()
    store.token = 'valid_token'
    await store.fetchCurrentUser()

    expect(store.userInfo.username).toBe('admin')
    expect(store.userInfo.roles).toContain('super_admin')
  })
})
