import { useUserStore } from '@/stores/user'

export const permissionDirective = {
  mounted(el, binding) {
    const { value } = binding
    if (value) {
      const userStore = useUserStore()
      if (!userStore.hasPermission(value)) {
        el.parentNode?.removeChild(el)
      }
    }
  }
}
