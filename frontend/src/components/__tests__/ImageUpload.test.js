import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'

// Mock Pinia store
vi.mock('@/stores/user', () => ({
  useUserStore: vi.fn(() => ({
    token: 'test_token',
    userInfo: { id: 1, username: 'admin' },
    hasPermission: vi.fn(() => true)
  }))
}))

// Mock Element Plus
vi.mock('element-plus', () => ({
  ElMessage: { error: vi.fn() }
}))

import ImageUpload from '../common/ImageUpload.vue'

describe('ImageUpload 组件', () => {
  it('should render with empty modelValue', () => {
    const wrapper = mount(ImageUpload, {
      props: {
        modelValue: ''
      },
      global: {
        stubs: {
          'el-upload': { template: '<div class="el-upload-stub"><slot /></div>' },
          'el-icon': { template: '<span class="el-icon-stub"><slot /></span>' },
          'el-image': { template: '<img class="el-image-stub" />' },
          'el-button': { template: '<button class="el-button-stub"><slot /></button>' },
          'Plus': { template: '<span>+</span>' }
        }
      }
    })
    expect(wrapper.exists()).toBe(true)
  })

  it('should accept modelValue prop', () => {
    const wrapper = mount(ImageUpload, {
      props: {
        modelValue: 'https://example.com/image.jpg'
      },
      global: {
        stubs: {
          'el-upload': { template: '<div class="el-upload-stub"><slot /></div>' },
          'el-icon': { template: '<span class="el-icon-stub"><slot /></span>' },
          'el-image': { template: '<img class="el-image-stub" />' },
          'el-button': { template: '<button class="el-button-stub"><slot /></button>' },
          'Plus': { template: '<span>+</span>' }
        }
      }
    })
    expect(wrapper.props('modelValue')).toBe('https://example.com/image.jpg')
  })
})
