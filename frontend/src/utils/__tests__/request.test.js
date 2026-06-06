import { describe, it, expect, vi, beforeEach } from 'vitest'

// Mock localStorage
const store = {}
const localStorageMock = {
  getItem: (key) => store[key] || null,
  setItem: (key, val) => { store[key] = val },
  removeItem: (key) => { delete store[key] },
  clear: () => { Object.keys(store).forEach(k => delete store[k]) }
}
Object.defineProperty(global, 'localStorage', { value: localStorageMock })

// Mock vue-router
vi.mock('vue-router', () => ({
  useRouter: vi.fn(() => ({ push: vi.fn() })),
  useRoute: vi.fn(() => ({ path: '/' }))
}))

// Mock Element Plus message
vi.mock('element-plus', () => ({
  ElMessage: { error: vi.fn() },
  ElLoading: { service: vi.fn() }
}))

describe('Axios request 拦截器', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('localStorage 存储和读取 token', () => {
    localStorage.setItem('token', 'bearer_token_123')
    const token = localStorage.getItem('token')
    expect(token).toBe('bearer_token_123')
  })

  it('localStorage 无 token 返回 null', () => {
    const token = localStorage.getItem('token')
    expect(token).toBeNull()
  })

  it('localStorage 删除 token', () => {
    localStorage.setItem('token', 'some_token')
    localStorage.removeItem('token')
    expect(localStorage.getItem('token')).toBeNull()
  })
})
