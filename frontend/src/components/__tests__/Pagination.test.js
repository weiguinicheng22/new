import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import Pagination from '../common/Pagination.vue'

describe('Pagination 组件', () => {
  it('should render with valid props', () => {
    const wrapper = mount(Pagination, {
      props: {
        total: 100,
        page: 1,
        pageSize: 10
      },
      global: {
        stubs: {
          'el-pagination': {
            template: '<div class="el-pagination-stub"><slot /></div>',
            props: ['total', 'pageSize', 'currentPage', 'layout', 'background']
          }
        }
      }
    })
    expect(wrapper.exists()).toBe(true)
    expect(wrapper.props('total')).toBe(100)
    expect(wrapper.props('page')).toBe(1)
  })

  it('should handle zero total', () => {
    const wrapper = mount(Pagination, {
      props: {
        total: 0,
        page: 1,
        pageSize: 10
      },
      global: {
        stubs: {
          'el-pagination': {
            template: '<div class="el-pagination-stub"><slot /></div>',
            props: ['total', 'pageSize', 'currentPage', 'layout', 'background']
          }
        }
      }
    })
    expect(wrapper.exists()).toBe(true)
    expect(wrapper.props('total')).toBe(0)
  })
})
