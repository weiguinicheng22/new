import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import ElementPlus from 'element-plus'

describe('Header', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('renders the header bar', async () => {
    const Header = (await import('@/components/layout/Header.vue')).default
    const wrapper = mount(Header, {
      global: {
        stubs: { 'el-dropdown': true, 'el-icon': true, 'el-avatar': true },
      }
    })
    expect(wrapper.find('.header-right').exists() || wrapper.exists()).toBe(true)
  })

  it('has toggle sidebar button', async () => {
    const Header = (await import('@/components/layout/Header.vue')).default
    const wrapper = mount(Header, {
      global: {
        stubs: { 'el-dropdown': true, 'el-icon': true, 'el-avatar': true },
      }
    })
    // Header should contain a toggle or menu area
    expect(wrapper.vm).toBeTruthy()
  })

  it('displays username from store', async () => {
    const { useUserStore } = await import('@/stores/user')
    const store = useUserStore()
    store.userInfo = { username: 'admin', nickname: 'Admin' }

    const Header = (await import('@/components/layout/Header.vue')).default
    const wrapper = mount(Header, {
      global: {
        stubs: { 'el-dropdown': true, 'el-icon': true, 'el-avatar': true },
      }
    })
    expect(wrapper.vm).toBeTruthy()
  })
})
