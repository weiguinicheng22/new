import request from './request'

export function getPermissionTree() {
  return request.get('/api/permissions/tree')
}

export function getPermissionsByRole(roleId) {
  return request.get(`/api/permissions/role/${roleId}`)
}
