import axios from 'axios'

// 从环境变量或本地存储获取Token
const getToken = () => {
  return localStorage.getItem('auth_token') || process.env.VUE_APP_AUTH_TOKEN || ''
}

const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    const token = getToken()
    if (token) {
      // 添加Authorization头
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('请求失败:', error)
    
    // 处理401未授权错误
    if (error.response && error.response.status === 401) {
      console.error('认证失败，请检查Token配置')
    }
    
    return Promise.reject(error)
  }
)

export default request

// API接口
export const api = {
  // 健康检查
  health: () => request.get('/health'),
  
  // 终端管理
  getTerminals: () => request.get('/terminals'),
  getOnlineTerminals: () => request.get('/terminals/online'),
  getTerminal: (agentId) => request.get(`/terminals/${agentId}`),
  
  // 终端详情
  getProcesses: (agentId) => request.get(`/terminals/${agentId}/processes`),
  getPorts: (agentId) => request.get(`/terminals/${agentId}/ports`),
  getPackages: (agentId) => request.get(`/terminals/${agentId}/packages`),
  getNetworkTopology: (agentId) => request.get(`/terminals/${agentId}/network-topology`),
  getTrafficStats: (agentId) => request.get(`/terminals/${agentId}/traffic-stats`),
  getSecurityBaseline: (agentId) => request.get(`/terminals/${agentId}/security-baseline`),
  getAlerts: (agentId) => request.get(`/terminals/${agentId}/alerts`),
  
  // 统计信息
  getStatistics: () => request.get('/terminals/statistics'),
  
  // 告警管理
  getAllAlerts: () => request.get('/terminals/alerts/all'),
  getOpenAlerts: () => request.get('/terminals/alerts/open'),
  resolveAlert: (alertId, note) => request.put(`/terminals/alerts/${alertId}/resolve`, { note })
}
