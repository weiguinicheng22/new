import { describe, it, expect, vi } from 'vitest'

// Mock axios
vi.mock('@/api/request', () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  }
}))

describe('Auth API', () => {
  it('exports login function', async () => {
    const auth = await import('@/api/auth')
    expect(typeof auth.login).toBe('function')
  })

  it('exports getCurrentUser function', async () => {
    const auth = await import('@/api/auth')
    expect(typeof auth.getCurrentUser).toBe('function')
  })

  it('exports logout function', async () => {
    const auth = await import('@/api/auth')
    expect(typeof auth.logout).toBe('function')
  })

  it('login calls correct endpoint', async () => {
    const request = (await import('@/api/request')).default
    request.post.mockResolvedValue({ code: 200, data: { token: 'abc' } })

    const auth = await import('@/api/auth')
    await auth.login({ username: 'admin', password: 'admin123' })

    expect(request.post).toHaveBeenCalledWith('/api/auth/login', {
      username: 'admin',
      password: 'admin123'
    })
  })

  it('logout calls correct endpoint', async () => {
    const request = (await import('@/api/request')).default
    request.post.mockResolvedValue({ code: 200 })

    const auth = await import('@/api/auth')
    await auth.logout()

    expect(request.post).toHaveBeenCalledWith('/api/auth/logout')
  })
})
