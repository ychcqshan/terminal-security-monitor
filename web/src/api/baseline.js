import request from '@/utils/request'

// 获取所有基线检查结果
export function getBaselineList() {
  return request({
    url: '/baselines',
    method: 'get'
  })
}

// 获取Agent的基线检查结果
export function getAgentBaseline(agentId) {
  return request({
    url: `/baselines/agent/${agentId}`,
    method: 'get'
  })
}

// 更新基线规则
export function updateBaselineRule(data) {
  return request({
    url: '/baselines/rule',
    method: 'put',
    data
  })
}

// 删除基线规则
export function deleteBaselineRule(ruleId) {
  return request({
    url: `/baselines/rule/${ruleId}`,
    method: 'delete'
  })
}

// 添加基线规则
export function addBaselineRule(data) {
  return request({
    url: '/baselines/rule',
    method: 'post',
    data
  })
}
