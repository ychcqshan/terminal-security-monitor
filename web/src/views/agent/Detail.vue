<template>
  <div class="agent-detail">
    <!-- Agent基本信息 -->
    <el-card class="info-card">
      <template #header>
        <div class="card-header">
          <span>Agent详情 - {{ agentId }}</span>
          <el-button @click="$router.back()">
            <el-icon><Back /></el-icon>
            返回
          </el-button>
        </div>
      </template>
      <el-descriptions :column="4" border>
        <el-descriptions-item label="Agent ID">{{ agentInfo.agent_id }}</el-descriptions-item>
        <el-descriptions-item label="主机名">{{ agentInfo.hostname }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ agentInfo.ip_address }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="agentInfo.status === 'ONLINE' ? 'success' : 'info'">
            {{ agentInfo.status === 'ONLINE' ? '在线' : '离线' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="操作系统">{{ agentInfo.os_version }}</el-descriptions-item>
        <el-descriptions-item label="Agent版本">{{ agentInfo.agent_version }}</el-descriptions-item>
        <el-descriptions-item label="最后上线">{{ agentInfo.last_seen }}</el-descriptions-item>
        <el-descriptions-item label="注册时间">{{ agentInfo.created_at }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 标签页 -->
    <el-card style="margin-top: 20px">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <!-- 进程信息 -->
        <el-tab-pane label="进程信息" name="processes">
          <div class="tab-header">
            <el-input
              v-model="processSearch"
              placeholder="搜索进程"
              style="width: 300px"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="fetchProcesses">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <el-table
            v-loading="processesLoading"
            :data="filteredProcesses"
            style="width: 100%; margin-top: 15px"
            max-height="400"
          >
            <el-table-column prop="pid" label="PID" width="80" />
            <el-table-column prop="name" label="进程名称" width="200" />
            <el-table-column prop="cmdline" label="命令行" min-width="300" show-overflow-tooltip />
            <el-table-column prop="cpu_percent" label="CPU%" width="100" />
            <el-table-column prop="memory_percent" label="内存%" width="100" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getProcessStatusType(row.status)">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="user" label="用户" width="100" />
          </el-table>
        </el-tab-pane>

        <!-- 端口信息 -->
        <el-tab-pane label="开放端口" name="ports">
          <div class="tab-header">
            <el-input
              v-model="portSearch"
              placeholder="搜索端口"
              style="width: 300px"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="fetchPorts">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <el-table
            v-loading="portsLoading"
            :data="filteredPorts"
            style="width: 100%; margin-top: 15px"
            max-height="400"
          >
            <el-table-column prop="port" label="端口" width="100" />
            <el-table-column prop="protocol" label="协议" width="100" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'LISTEN' ? 'success' : 'info'">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="address" label="绑定地址" width="200" />
            <el-table-column prop="pid" label="进程PID" width="100" />
            <el-table-column prop="process_name" label="进程名称" width="200" />
            <el-table-column prop="user" label="用户" width="100" />
          </el-table>
        </el-tab-pane>

        <!-- 安装软件 -->
        <el-tab-pane label="安装软件" name="packages">
          <div class="tab-header">
            <el-input
              v-model="packageSearch"
              placeholder="搜索软件"
              style="width: 300px"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="fetchPackages">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <el-table
            v-loading="packagesLoading"
            :data="filteredPackages"
            style="width: 100%; margin-top: 15px"
            max-height="400"
          >
            <el-table-column prop="name" label="软件名称" width="250" />
            <el-table-column prop="version" label="版本" width="200" />
            <el-table-column prop="vendor" label="厂商" width="200" />
            <el-table-column prop="install_date" label="安装日期" width="180" />
            <el-table-column prop="size" label="大小" width="100" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link>详情</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 网络连接 -->
        <el-tab-pane label="网络连接" name="network">
          <div class="tab-header">
            <el-input
              v-model="networkSearch"
              placeholder="搜索连接"
              style="width: 300px"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="fetchNetwork">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <el-table
            v-loading="networkLoading"
            :data="filteredNetwork"
            style="width: 100%; margin-top: 15px"
            max-height="400"
          >
            <el-table-column prop="protocol" label="协议" width="100" />
            <el-table-column prop="local_address" label="本地地址" width="200" />
            <el-table-column prop="local_port" label="本地端口" width="120" />
            <el-table-column prop="remote_address" label="远程地址" width="200" />
            <el-table-column prop="remote_port" label="远程端口" width="120" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getConnectionStatusType(row.status)">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="pid" label="进程PID" width="100" />
            <el-table-column prop="process_name" label="进程名称" width="200" />
          </el-table>

          <!-- 网络拓扑图 -->
          <div v-if="networkData.length > 0" style="margin-top: 30px">
            <h4>网络拓扑</h4>
            <div ref="networkChartRef" style="width: 100%; height: 400px"></div>
          </div>
        </el-tab-pane>

        <!-- 流量统计 -->
        <el-tab-pane label="流量统计" name="traffic">
          <div class="tab-header">
            <el-button type="primary" @click="fetchTrafficStats">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <div ref="trafficChartRef" style="width: 100%; height: 400px; margin-top: 15px"></div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const route = useRoute()
const agentId = route.params.id

const activeTab = ref('processes')

// Agent信息
const agentInfo = ref({
  agent_id: agentId,
  hostname: 'server-01',
  ip_address: '192.168.1.101',
  os_version: 'Linux Ubuntu 20.04',
  agent_version: '1.0.0',
  status: 'ONLINE',
  last_seen: '2026-01-13T21:30:00',
  created_at: '2026-01-13T10:00:00'
})

// 进程相关
const processesLoading = ref(false)
const processSearch = ref('')
const processesData = ref([])

const filteredProcesses = computed(() => {
  if (!processSearch.value) return processesData.value
  return processesData.value.filter(p =>
    p.name.toLowerCase().includes(processSearch.value.toLowerCase()) ||
    p.cmdline.toLowerCase().includes(processSearch.value.toLowerCase())
  )
})

// 端口相关
const portsLoading = ref(false)
const portSearch = ref('')
const portsData = ref([])

const filteredPorts = computed(() => {
  if (!portSearch.value) return portsData.value
  return portsData.value.filter(p =>
    p.port.toString().includes(portSearch.value) ||
    p.process_name.toLowerCase().includes(portSearch.value.toLowerCase())
  )
})

// 软件相关
const packagesLoading = ref(false)
const packageSearch = ref('')
const packagesData = ref([])

const filteredPackages = computed(() => {
  if (!packageSearch.value) return packagesData.value
  return packagesData.value.filter(p =>
    p.name.toLowerCase().includes(packageSearch.value.toLowerCase()) ||
    p.version.toLowerCase().includes(packageSearch.value.toLowerCase())
  )
})

// 网络相关
const networkLoading = ref(false)
const networkSearch = ref('')
const networkData = ref([])
const networkChartRef = ref(null)
let networkChartInstance = null

const filteredNetwork = computed(() => {
  if (!networkSearch.value) return networkData.value
  return networkData.value.filter(n =>
    n.remote_address.includes(networkSearch.value) ||
    n.remote_port.toString().includes(networkSearch.value)
  )
})

// 流量图表
const trafficChartRef = ref(null)
let trafficChartInstance = null

const getProcessStatusType = (status) => {
  const map = {
    running: 'success',
    sleeping: 'info',
    stopped: 'danger'
  }
  return map[status] || 'info'
}

const getConnectionStatusType = (status) => {
  const map = {
    ESTABLISHED: 'success',
    LISTEN: 'primary',
    TIME_WAIT: 'warning',
    CLOSE_WAIT: 'danger'
  }
  return map[status] || 'info'
}

// 模拟数据加载
const fetchProcesses = async () => {
  processesLoading.value = true
  setTimeout(() => {
    processesData.value = [
      { pid: 1, name: 'systemd', cmdline: '/sbin/init', cpu_percent: 0.1, memory_percent: 0.2, status: 'running', user: 'root' },
      { pid: 1234, name: 'nginx', cmdline: 'nginx: master process', cpu_percent: 0.5, memory_percent: 1.2, status: 'running', user: 'root' },
      { pid: 1235, name: 'nginx', cmdline: 'nginx: worker process', cpu_percent: 2.1, memory_percent: 3.5, status: 'running', user: 'www-data' },
      { pid: 2345, name: 'mysql', cmdline: '/usr/sbin/mysqld', cpu_percent: 15.2, memory_percent: 25.3, status: 'running', user: 'mysql' },
      { pid: 3456, name: 'redis-server', cmdline: '/usr/bin/redis-server', cpu_percent: 0.3, memory_percent: 0.8, status: 'running', user: 'redis' },
      { pid: 4567, name: 'python3', cmdline: 'python3 agent.py', cpu_percent: 1.5, memory_percent: 2.1, status: 'running', user: 'root' }
    ]
    processesLoading.value = false
  }, 500)
}

const fetchPorts = async () => {
  portsLoading.value = true
  setTimeout(() => {
    portsData.value = [
      { port: 22, protocol: 'TCP', status: 'LISTEN', address: '0.0.0.0', pid: 1234, process_name: 'sshd', user: 'root' },
      { port: 80, protocol: 'TCP', status: 'LISTEN', address: '0.0.0.0', pid: 1235, process_name: 'nginx', user: 'root' },
      { port: 443, protocol: 'TCP', status: 'LISTEN', address: '0.0.0.0', pid: 1235, process_name: 'nginx', user: 'root' },
      { port: 3306, protocol: 'TCP', status: 'LISTEN', address: '127.0.0.1', pid: 2345, process_name: 'mysql', user: 'mysql' },
      { port: 6379, protocol: 'TCP', status: 'LISTEN', address: '127.0.0.1', pid: 3456, process_name: 'redis', user: 'redis' }
    ]
    portsLoading.value = false
  }, 500)
}

const fetchPackages = async () => {
  packagesLoading.value = true
  setTimeout(() => {
    packagesData.value = [
      { name: 'nginx', version: '1.18.0', vendor: 'Nginx', install_date: '2024-01-15', size: '12MB' },
      { name: 'mysql-server', version: '8.0.28', vendor: 'Oracle', install_date: '2024-01-20', size: '450MB' },
      { name: 'redis-server', version: '6.0.16', vendor: 'Redis', install_date: '2024-02-01', size: '8MB' },
      { name: 'python3', version: '3.8.10', vendor: 'Python', install_date: '2023-12-01', size: '35MB' },
      { name: 'docker-ce', version: '24.0.7', vendor: 'Docker', install_date: '2024-03-10', size: '120MB' },
      { name: 'git', version: '2.25.1', vendor: 'Git', install_date: '2023-11-20', size: '45MB' }
    ]
    packagesLoading.value = false
  }, 500)
}

const fetchNetwork = async () => {
  networkLoading.value = true
  setTimeout(() => {
    networkData.value = [
      { protocol: 'TCP', local_address: '192.168.1.101', local_port: 22, remote_address: '192.168.1.50', remote_port: 54321, status: 'ESTABLISHED', pid: 1234, process_name: 'sshd' },
      { protocol: 'TCP', local_address: '192.168.1.101', local_port: 3306, remote_address: '192.168.1.101', remote_port: 54322, status: 'ESTABLISHED', pid: 2345, process_name: 'mysql' },
      { protocol: 'TCP', local_address: '192.168.1.101', local_port: 443, remote_address: '203.0.113.50', remote_port: 54323, status: 'ESTABLISHED', pid: 1235, process_name: 'nginx' },
      { protocol: 'TCP', local_address: '192.168.1.101', local_port: 443, remote_address: '203.0.113.60', remote_port: 54324, status: 'ESTABLISHED', pid: 1235, process_name: 'nginx' },
      { protocol: 'UDP', local_address: '0.0.0.0', local_port: 123, remote_address: '', remote_port: 0, status: '', pid: 1, process_name: 'systemd' }
    ]
    networkLoading.value = false

    // 绘制网络拓扑图
    initNetworkChart()
  }, 500)
}

const initNetworkChart = () => {
  if (!networkChartRef.value) return

  if (networkChartInstance) {
    networkChartInstance.dispose()
  }

  networkChartInstance = echarts.init(networkChartRef.value)

  const nodes = [
    { id: '0', name: agentId, symbolSize: 50, category: 0 },
    { id: '1', name: '192.168.1.50', symbolSize: 30, category: 1 },
    { id: '2', name: '203.0.113.50', symbolSize: 30, category: 2 },
    { id: '3', name: '203.0.113.60', symbolSize: 30, category: 2 }
  ]

  const links = [
    { source: '0', target: '1' },
    { source: '0', target: '2' },
    { source: '0', target: '3' }
  ]

  networkChartInstance.setOption({
    title: {
      text: '网络连接拓扑',
      left: 'center'
    },
    tooltip: {},
    legend: {
      data: ['Agent', '内网', '外网'],
      top: 'bottom'
    },
    series: [{
      type: 'graph',
      layout: 'force',
      data: nodes,
      links: links,
      categories: [{ name: 'Agent' }, { name: '内网' }, { name: '外网' }],
      roam: true,
      label: {
        show: true,
        position: 'right',
        formatter: '{b}'
      },
      force: {
        repulsion: 300,
        edgeLength: 100
      }
    }]
  })
}

const fetchTrafficStats = async () => {
  setTimeout(() => {
    if (!trafficChartRef.value) return

    if (trafficChartInstance) {
      trafficChartInstance.dispose()
    }

    trafficChartInstance = echarts.init(trafficChartRef.value)

    trafficChartInstance.setOption({
      title: {
        text: '网络流量统计',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['入站流量', '出站流量'],
        top: 'bottom'
      },
      xAxis: {
        type: 'category',
        data: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00', '24:00']
      },
      yAxis: {
        type: 'value',
        name: 'MB'
      },
      series: [
        {
          name: '入站流量',
          type: 'line',
          smooth: true,
          data: [120, 132, 101, 134, 90, 230, 210]
        },
        {
          name: '出站流量',
          type: 'line',
          smooth: true,
          data: [220, 182, 191, 234, 290, 330, 310]
        }
      ]
    })
  }, 300)
}

const handleTabChange = (tabName) => {
  if (tabName === 'processes' && processesData.value.length === 0) {
    fetchProcesses()
  } else if (tabName === 'ports' && portsData.value.length === 0) {
    fetchPorts()
  } else if (tabName === 'packages' && packagesData.value.length === 0) {
    fetchPackages()
  } else if (tabName === 'network' && networkData.value.length === 0) {
    fetchNetwork()
  } else if (tabName === 'traffic') {
    fetchTrafficStats()
  }
}

onMounted(() => {
  fetchProcesses()
})

onBeforeUnmount(() => {
  networkChartInstance?.dispose()
  trafficChartInstance?.dispose()
})
</script>

<style scoped>
.agent-detail {
  padding: 0;
}

.info-card {
  margin-bottom: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
</style>
