import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

vi.mock('vue-router', () => ({
  useRouter: () => ({ currentRoute: { value: { path: '/dashboard' } } }),
  useRoute: () => ({ path: '/dashboard' }),
}))

describe('Sidebar', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('renders navigation menu', async () => {
    const Sidebar = (await import('@/components/layout/Sidebar.vue')).default
    const wrapper = mount(Sidebar, {
      global: {
        stubs: {
          'el-menu': { template: '<div><slot /></div>' },
          'el-menu-item': { template: '<div><slot /></div>' },
          'el-sub-menu': { template: '<div><slot /></div>' },
          'el-icon': { template: '<span />' },
        },
      }
    })
    expect(wrapper.vm).toBeTruthy()
  })

  it('filters menu items based on permissions', async () => {
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    store.userInfo = {
      username: 'viewer',
      roles: ['viewer'],
      permissions: ['news:page', 'comment:page', 'category:page']
    }

    const Sidebar = (await import('@/components/layout/Sidebar.vue')).default
    const wrapper = mount(Sidebar, {
      global: {
        stubs: {
          'el-menu': { template: '<div><slot /></div>' },
          'el-menu-item': { template: '<div><slot /></div>' },
          'el-sub-menu': { template: '<div><slot /></div>' },
          'el-icon': { template: '<span />' },
        },
      }
    })
    // viewer should not see user/role management menus
    expect(wrapper.vm.hasPerm('user:page')).toBe(false)
    expect(wrapper.vm.hasPerm('role:page')).toBe(false)
    expect(wrapper.vm.hasPerm('news:page')).toBe(true)
  })
})
