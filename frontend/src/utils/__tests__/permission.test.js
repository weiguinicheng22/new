import { describe, it, expect, vi } from 'vitest'

vi.mock('@/stores/user', () => ({
  useUserStore: vi.fn()
}))

import { useUserStore } from '@/stores/user'
import { hasPermission, hasAnyRole } from '../permission'

describe('hasPermission', () => {
  it('should delegate to userStore.hasPermission', () => {
    const mockStore = {
      hasPermission: vi.fn().mockReturnValue(true)
    }
    useUserStore.mockReturnValue(mockStore)

    const result = hasPermission('news:create')
    expect(result).toBe(true)
    expect(mockStore.hasPermission).toHaveBeenCalledWith('news:create')
  })

  it('should return false when store denies permission', () => {
    useUserStore.mockReturnValue({
      hasPermission: vi.fn().mockReturnValue(false)
    })
    expect(hasPermission('user:delete')).toBe(false)
  })
})

describe('hasAnyRole', () => {
  it('should delegate to userStore.hasAnyRole', () => {
    const mockStore = {
      hasAnyRole: vi.fn().mockReturnValue(true)
    }
    useUserStore.mockReturnValue(mockStore)

    const result = hasAnyRole(['editor', 'viewer'])
    expect(result).toBe(true)
    expect(mockStore.hasAnyRole).toHaveBeenCalledWith(['editor', 'viewer'])
  })

  it('should return false when store denies role', () => {
    useUserStore.mockReturnValue({
      hasAnyRole: vi.fn().mockReturnValue(false)
    })
    expect(hasAnyRole(['admin'])).toBe(false)
  })
})
