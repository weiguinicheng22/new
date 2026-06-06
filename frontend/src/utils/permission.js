import { useUserStore } from '@/stores/user'

export function hasPermission(perm) {
  const userStore = useUserStore()
  return userStore.hasPermission(perm)
}

export function hasAnyRole(roles) {
  const userStore = useUserStore()
  return userStore.hasAnyRole(roles)
}
