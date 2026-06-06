import request from './request'

export function getCommentList(params) {
  return request.get('/api/comments', { params })
}

export function createComment(data) {
  return request.post('/api/comments', data)
}

export function approveComment(id) {
  return request.put(`/api/comments/${id}/approve`)
}

export function deleteComment(id) {
  return request.delete(`/api/comments/${id}`)
}
