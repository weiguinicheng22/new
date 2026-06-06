import request from './request'

export function getNewsList(params) {
  return request.get('/api/news', { params })
}

export function getNewsById(id) {
  return request.get(`/api/news/${id}`)
}

export function createNews(data) {
  return request.post('/api/news', data)
}

export function updateNews(id, data) {
  return request.put(`/api/news/${id}`, data)
}

export function deleteNews(id) {
  return request.delete(`/api/news/${id}`)
}

export function submitNews(id) {
  return request.put(`/api/news/${id}/submit`)
}

export function approveNews(id, data) {
  return request.put(`/api/news/${id}/approve`, data)
}

export function rejectNews(id, data) {
  return request.put(`/api/news/${id}/reject`, data)
}

export function publishNews(id) {
  return request.put(`/api/news/${id}/publish`)
}

export function unpublishNews(id) {
  return request.put(`/api/news/${id}/unpublish`)
}
