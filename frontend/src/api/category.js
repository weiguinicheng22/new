import request from './request'

export function getCategoryList(params) {
  return request.get('/api/categories', { params })
}

export function getAllCategories() {
  return request.get('/api/categories/all', { params: { tree: false } })
}

export function getCategoryTree() {
  return request.get('/api/categories/all', { params: { tree: true } })
}

export function getCategoryById(id) {
  return request.get(`/api/categories/${id}`)
}

export function createCategory(data) {
  return request.post('/api/categories', data)
}

export function updateCategory(id, data) {
  return request.put(`/api/categories/${id}`, data)
}

export function deleteCategory(id) {
  return request.delete(`/api/categories/${id}`)
}
