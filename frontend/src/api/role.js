import request from './request'

export function getRoleList(params) {
  return request.get('/api/roles', { params })
}

export function getAllRoles() {
  return request.get('/api/roles/all')
}

export function getRoleById(id) {
  return request.get(`/api/roles/${id}`)
}

export function createRole(data) {
  return request.post('/api/roles', data)
}

export function updateRole(id, data) {
  return request.put(`/api/roles/${id}`, data)
}

export function deleteRole(id) {
  return request.delete(`/api/roles/${id}`)
}
