import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'

// Mock Quill
vi.mock('quill', () => ({
  default: vi.fn().mockImplementation(() => ({
    on: vi.fn(),
    root: { innerHTML: '' },
    setContents: vi.fn(),
    getContents: vi.fn(() => ({ ops: [] })),
    enable: vi.fn(),
    disable: vi.fn(),
  })),
}))

describe('RichEditor', () => {
  it('renders editor container', async () => {
    const RichEditor = (await import('@/components/common/RichEditor.vue')).default
    const wrapper = mount(RichEditor, {
      props: { modelValue: '<p>hello</p>' }
    })
    expect(wrapper.find('.rich-editor').exists()).toBe(true)
  })

  it('accepts initial modelValue', async () => {
    const RichEditor = (await import('@/components/common/RichEditor.vue')).default
    const wrapper = mount(RichEditor, {
      props: { modelValue: '<p>test content</p>' }
    })
    // Quill is mocked so we just verify mount succeeded
    expect(wrapper.vm).toBeTruthy()
  })

  it('supports readonly prop', async () => {
    const RichEditor = (await import('@/components/common/RichEditor.vue')).default
    const wrapper = mount(RichEditor, {
      props: { modelValue: '', readonly: true }
    })
    expect(wrapper.props('readonly')).toBe(true)
  })

  it('has placeholder prop', async () => {
    const RichEditor = (await import('@/components/common/RichEditor.vue')).default
    const wrapper = mount(RichEditor, {
      props: { modelValue: '', placeholder: 'Enter text...' }
    })
    expect(wrapper.props('placeholder')).toBe('Enter text...')
  })
})
