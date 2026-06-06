import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAppStore } from '../app'

describe('useAppStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('should initialize with sidebar expanded', () => {
    const store = useAppStore()
    expect(store.sidebarCollapsed).toBe(false)
  })

  it('should toggle sidebar', () => {
    const store = useAppStore()
    store.toggleSidebar()
    expect(store.sidebarCollapsed).toBe(true)
    store.toggleSidebar()
    expect(store.sidebarCollapsed).toBe(false)
  })

  it('should set breadcrumb', () => {
    const store = useAppStore()
    store.setBreadcrumb(['Dashboard', 'News'])
    expect(store.breadcrumb).toEqual(['Dashboard', 'News'])
  })

  it('should initialize with empty breadcrumb', () => {
    const store = useAppStore()
    expect(store.breadcrumb).toEqual([])
  })
})
