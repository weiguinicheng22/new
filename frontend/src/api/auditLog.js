import request from './request'

export function getAuditLogList(params) {
  return request.get('/api/audit-logs', { params })
}
