import { describe, it, expect, vi } from 'vitest'
import { permissionDirective } from '../permission'

vi.mock('@/stores/user', () => ({
  useUserStore: vi.fn()
}))

import { useUserStore } from '@/stores/user'

describe('v-permission 指令', () => {
  it('should remove element when user lacks permission', () => {
    const mockStore = { hasPermission: vi.fn().mockReturnValue(false) }
    useUserStore.mockReturnValue(mockStore)

    const el = document.createElement('button')
    const parent = document.createElement('div')
    parent.appendChild(el)

    permissionDirective.mounted(el, { value: 'user:delete' })

    expect(mockStore.hasPermission).toHaveBeenCalledWith('user:delete')
    expect(parent.contains(el)).toBe(false)
  })

  it('should keep element when user has permission', () => {
    const mockStore = { hasPermission: vi.fn().mockReturnValue(true) }
    useUserStore.mockReturnValue(mockStore)

    const el = document.createElement('button')
    const parent = document.createElement('div')
    parent.appendChild(el)

    permissionDirective.mounted(el, { value: 'news:create' })

    expect(mockStore.hasPermission).toHaveBeenCalledWith('news:create')
    expect(parent.contains(el)).toBe(true)
  })

  it('should keep element when no binding value', () => {
    const el = document.createElement('button')
    const parent = document.createElement('div')
    parent.appendChild(el)

    permissionDirective.mounted(el, { value: null })
    expect(parent.contains(el)).toBe(true)
  })
})
