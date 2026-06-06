import { describe, it, expect, beforeEach, vi } from 'vitest'

describe('Router', () => {
  let router

  beforeEach(async () => {
    vi.resetModules()
    // Reset localStorage
    localStorage.clear()
    const { useUserStore } = await import('@/stores/user')
    const { createPinia, setActivePinia } = await import('pinia')
    const pinia = createPinia()
    setActivePinia(pinia)
  })

  it('has login route', async () => {
    const { default: router } = await import('@/router/index')
    const loginRoute = router.getRoutes().find(r => r.name === 'Login')
    expect(loginRoute).toBeDefined()
    expect(loginRoute.path).toBe('/login')
  })

  it('has dashboard route', async () => {
    const { default: router } = await import('@/router/index')
    const dashboardRoute = router.getRoutes().find(r => r.name === 'Dashboard')
    expect(dashboardRoute).toBeDefined()
    expect(dashboardRoute.path).toBe('dashboard')
  })

  it('has news management routes', async () => {
    const { default: router } = await import('@/router/index')
    const routes = router.getRoutes().map(r => r.name)
    expect(routes).toContain('NewsList')
    expect(routes).toContain('NewsCreate')
    expect(routes).toContain('NewsDetail')
    expect(routes).toContain('NewsEdit')
  })

  it('has 403 page route', async () => {
    const { default: router } = await import('@/router/index')
    const forbiddenRoute = router.getRoutes().find(r => r.name === 'Forbidden')
    expect(forbiddenRoute).toBeDefined()
  })

  it('has 404 catch-all route', async () => {
    const { default: router } = await import('@/router/index')
    const notFoundRoute = router.getRoutes().find(r => r.name === 'NotFound')
    expect(notFoundRoute).toBeDefined()
  })
})
