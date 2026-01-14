import request from '@/utils/request'

// 获取所有Agent列表
export function getAgentList() {
  return request({
    url: '/terminals',
    method: 'get'
  })
}

// 获取Agent详情
export function getAgentDetail(agentId) {
  return request({
    url: `/agents/${agentId}/detail`,
    method: 'get'
  })
}

// 获取Agent进程信息
export function getAgentProcesses(agentId) {
  return request({
    url: `/agents/${agentId}/processes`,
    method: 'get'
  })
}

// 获取Agent端口信息
export function getAgentPorts(agentId) {
  return request({
    url: `/agents/${agentId}/ports`,
    method: 'get'
  })
}

// 获取Agent软件包信息
export function getAgentPackages(agentId) {
  return request({
    url: `/agents/${agentId}/packages`,
    method: 'get'
  })
}

// 获取Agent网络拓扑
export function getAgentNetwork(agentId) {
  return request({
    url: `/agents/${agentId}/network`,
    method: 'get'
  })
}

// 获取Agent网络流量统计
export function getAgentTrafficStats(agentId) {
  return request({
    url: `/agents/${agentId}/traffic/stats`,
    method: 'get'
  })
}

// 获取Agent告警信息
export function getAgentAlerts(agentId) {
  return request({
    url: `/agents/${agentId}/alerts`,
    method: 'get'
  })
}

// 更新Agent状态（启用/禁用）
export function updateAgentStatus(agentId, status) {
  return request({
    url: `/agents/${agentId}/status`,
    method: 'put',
    data: { status }
  })
}

// 删除Agent
export function deleteAgent(agentId) {
  return request({
    url: `/agents/${agentId}`,
    method: 'delete'
  })
}
