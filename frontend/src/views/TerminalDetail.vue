<template>
  <div class="terminal-detail">
    <el-page-header @back="goBack" :content="`终端详情 - ${agentId}`" />
    
    <el-row :gutter="20" class="info-row">
      <el-col :span="24">
        <el-card>
          <template #header>基本信息</template>
          <el-descriptions :column="3" border>
            <el-descriptions-item label="Agent ID">{{ terminal.agentId }}</el-descriptions-item>
            <el-descriptions-item label="主机名">{{ terminal.hostname }}</el-descriptions-item>
            <el-descriptions-item label="IP地址">{{ terminal.ipAddress }}</el-descriptions-item>
            <el-descriptions-item label="MAC地址">{{ terminal.macAddress }}</el-descriptions-item>
            <el-descriptions-item label="操作系统">{{ terminal.osType }}</el-descriptions-item>
            <el-descriptions-item label="版本">{{ terminal.osVersion }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ formatTime(terminal.registerTime) }}</el-descriptions-item>
            <el-descriptions-item label="最后心跳">{{ formatTime(terminal.lastHeartbeat) }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="terminal.status === 'ONLINE' ? 'success' : 'danger'">
                {{ terminal.status === 'ONLINE' ? '在线' : '离线' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <el-tabs v-model="activeTab" class="tabs">
      <el-tab-pane label="进程信息" name="processes">
        <el-table :data="processes" stripe max-height="500">
          <el-table-column prop="pid" label="PID" width="80" />
          <el-table-column prop="name" label="进程名" width="150" />
          <el-table-column prop="username" label="用户" width="120" />
          <el-table-column prop="cpuPercent" label="CPU%" width="80" />
          <el-table-column prop="memoryPercent" label="内存%" width="80" />
          <el-table-column prop="numThreads" label="线程数" width="80" />
          <el-table-column prop="status" label="状态" width="80" />
          <el-table-column prop="cmdline" label="命令行" show-overflow-tooltip />
        </el-table>
      </el-tab-pane>
      
      <el-tab-pane label="端口信息" name="ports">
        <el-table :data="ports" stripe max-height="500">
          <el-table-column prop="localAddress" label="本地地址" width="150" />
          <el-table-column prop="localPort" label="端口" width="80" />
          <el-table-column prop="protocol" label="协议" width="80" />
          <el-table-column prop="status" label="状态" width="100" />
          <el-table-column prop="pid" label="PID" width="80" />
          <el-table-column prop="processName" label="进程名" />
        </el-table>
      </el-tab-pane>
      
      <el-tab-pane label="安装程序" name="packages">
        <el-table :data="packages" stripe max-height="500">
          <el-table-column prop="name" label="软件名" width="200" />
          <el-table-column prop="version" label="版本" width="150" />
          <el-table-column prop="manager" label="包管理器" width="120" />
          <el-table-column prop="architecture" label="架构" />
        </el-table>
      </el-tab-pane>
      
      <el-tab-pane label="安全基线" name="security">
        <el-table :data="securityBaseline" stripe>
          <el-table-column prop="checkType" label="检查类型" width="120" />
          <el-table-column prop="checkName" label="检查项" width="150" />
          <el-table-column prop="result" label="结果" width="100">
            <template #default="{ row }">
              <el-tag :type="getResultType(row.result)" size="small">{{ row.result }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="severity" label="严重性" width="100">
            <template #default="{ row }">
              <el-tag :type="getSeverityType(row.severity)" size="small">{{ row.severity }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="checkTime" label="检查时间" width="180" :formatter="formatRowTime" />
        </el-table>
      </el-tab-pane>
      
      <el-tab-pane label="告警信息" name="alerts">
        <el-table :data="alerts" stripe>
          <el-table-column prop="alertType" label="告警类型" width="150" />
          <el-table-column prop="severity" label="严重性" width="100">
            <template #default="{ row }">
              <el-tag :type="getSeverityType(row.severity)" size="small">{{ row.severity }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="标题" width="200" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" size="small">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createTime" label="创建时间" width="180" :formatter="formatRowTime" />
        </el-table>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const route = useRoute()
const router = useRouter()
const agentId = ref(route.params.agentId)
const terminal = ref({})
const activeTab = ref('processes')
const processes = ref([])
const ports = ref([])
const packages = ref([])
const securityBaseline = ref([])
const alerts = ref([])

const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

const formatRowTime = (row) => {
  return formatTime(row.checkTime || row.createTime)
}

const getResultType = (result) => {
  switch (result) {
    case 'pass': return 'success'
    case 'fail': return 'danger'
    case 'warning': return 'warning'
    default: return 'info'
  }
}

const getSeverityType = (severity) => {
  switch (severity) {
    case 'high': return 'danger'
    case 'medium': return 'warning'
    case 'low': return 'info'
    default: return 'primary'
  }
}

const getStatusType = (status) => {
  switch (status) {
    case 'OPEN': return 'danger'
    case 'IN_PROGRESS': return 'warning'
    case 'RESOLVED': return 'success'
    case 'CLOSED': return 'info'
    default: return 'primary'
  }
}

const getStatusText = (status) => {
  const statusMap = {
    'OPEN': '未解决',
    'IN_PROGRESS': '处理中',
    'RESOLVED': '已解决',
    'CLOSED': '已关闭'
  }
  return statusMap[status] || status
}

const goBack = () => {
  router.back()
}

const loadData = async () => {
  try {
    // 加载终端信息
    const terminalRes = await api.getTerminal(agentId.value)
    if (terminalRes.code === 200) {
      terminal.value = terminalRes.data
    }
    
    // 加载进程信息
    const processesRes = await api.getProcesses(agentId.value)
    if (processesRes.code === 200) {
      processes.value = processesRes.data
    }
    
    // 加载端口信息
    const portsRes = await api.getPorts(agentId.value)
    if (portsRes.code === 200) {
      ports.value = portsRes.data
    }
    
    // 加载安装程序
    const packagesRes = await api.getPackages(agentId.value)
    if (packagesRes.code === 200) {
      packages.value = packagesRes.data
    }
    
    // 加载安全基线
    const securityRes = await api.getSecurityBaseline(agentId.value)
    if (securityRes.code === 200) {
      securityBaseline.value = securityRes.data
    }
    
    // 加载告警
    const alertsRes = await api.getAlerts(agentId.value)
    if (alertsRes.code === 200) {
      alerts.value = alertsRes.data
    }
  } catch (error) {
    console.error('加载失败:', error)
    ElMessage.error('加载数据失败')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.terminal-detail {
  padding: 20px 0;
}

.info-row {
  margin-top: 20px;
}

.tabs {
  margin-top: 20px;
}
</style>
