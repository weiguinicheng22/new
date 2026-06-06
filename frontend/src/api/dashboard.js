import request from './request'

export function getDashboardStats() {
  return request.get('/api/dashboard/stats')
}

export function getDailyTrend(params) {
  return request.get('/api/dashboard/trend', { params })
}

export function getCategoryDistribution() {
  return request.get('/api/dashboard/category-distribution')
}
