import request from '@/utils/request'

// 获取告警列表
export function getAlertList(params) {
  return request({
    url: '/alerts',
    method: 'get',
    params
  })
}

// 获取告警详情
export function getAlertDetail(alertId) {
  return request({
    url: `/alerts/${alertId}`,
    method: 'get'
  })
}

// 标记告警为已处理
export function handleAlert(alertId, handleResult) {
  return request({
    url: `/alerts/${alertId}/handle`,
    method: 'put',
    data: { handleResult }
  })
}

// 批量处理告警
export function batchHandleAlerts(alertIds, handleResult) {
  return request({
    url: '/alerts/batch/handle',
    method: 'put',
    data: { alertIds, handleResult }
  })
}

// 删除告警
export function deleteAlert(alertId) {
  return request({
    url: `/alerts/${alertId}`,
    method: 'delete'
  })
}

// 获取告警统计
export function getAlertStats() {
  return request({
    url: '/alerts/stats',
    method: 'get'
  })
}
