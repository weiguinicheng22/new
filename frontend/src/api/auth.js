import request from './request'

export function login(data) {
  return request.post('/api/auth/login', data)
}

export function register(data) {
  return request.post('/api/auth/register', data)
}

export function refreshToken(data) {
  return request.post('/api/auth/refresh', data)
}

export function logout() {
  return request.post('/api/auth/logout')
}

export function getCaptcha() {
  return request.get('/api/auth/captcha')
}

export function getCurrentUser() {
  return request.get('/api/auth/me')
}

export function changePassword(data) {
  return request.put('/api/auth/password', data)
}
