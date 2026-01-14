<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon agent">
              <el-icon :size="40"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.agentCount }}</div>
              <div class="stat-label">Agent总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon online">
              <el-icon :size="40"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.onlineCount }}</div>
              <div class="stat-label">在线Agent</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon alert">
              <el-icon :size="40"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.alertCount }}</div>
              <div class="stat-label">告警数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon baseline">
              <el-icon :size="40"><Shield /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.baselineCount }}</div>
              <div class="stat-label">基线检查</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>Agent在线状态</span>
            </div>
          </template>
          <div ref="chartRef" style="width: 100%; height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>告警统计</span>
            </div>
          </template>
          <div ref="alertChartRef" style="width: 100%; height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近告警</span>
              <el-button type="primary" link @click="$router.push('/alerts')">
                查看全部
              </el-button>
            </div>
          </template>
          <el-table :data="recentAlerts" style="width: 100%">
            <el-table-column prop="level" label="等级" width="100">
              <template #default="{ row }">
                <el-tag :type="getAlertLevelType(row.level)">
                  {{ getAlertLevelText(row.level) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="agent_id" label="Agent" width="150" />
            <el-table-column prop="message" label="告警内容" />
            <el-table-column prop="created_at" label="时间" width="180" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link @click="viewAlertDetail(row)">
                  查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'

const chartRef = ref(null)
const alertChartRef = ref(null)
let chartInstance = null
let alertChartInstance = null

const stats = ref({
  agentCount: 12,
  onlineCount: 10,
  alertCount: 5,
  baselineCount: 48
})

const recentAlerts = ref([
  {
    id: 1,
    level: 'HIGH',
    agent_id: 'agent-001',
    message: '发现未授权的外部连接',
    created_at: '2026-01-13 21:30:00'
  },
  {
    id: 2,
    level: 'MEDIUM',
    agent_id: 'agent-002',
    message: '进程占用CPU过高',
    created_at: '2026-01-13 21:25:00'
  },
  {
    id: 3,
    level: 'LOW',
    agent_id: 'agent-003',
    message: '系统基线检查未通过',
    created_at: '2026-01-13 21:20:00'
  },
  {
    id: 4,
    level: 'HIGH',
    agent_id: 'agent-001',
    message: '发现可疑网络流量',
    created_at: '2026-01-13 21:15:00'
  },
  {
    id: 5,
    level: 'MEDIUM',
    agent_id: 'agent-004',
    message: '开放端口过多',
    created_at: '2026-01-13 21:10:00'
  }
])

const getAlertLevelType = (level) => {
  const map = {
    HIGH: 'danger',
    MEDIUM: 'warning',
    LOW: 'info'
  }
  return map[level] || 'info'
}

const getAlertLevelText = (level) => {
  const map = {
    HIGH: '高',
    MEDIUM: '中',
    LOW: '低'
  }
  return map[level] || level
}

const viewAlertDetail = (alert) => {
  console.log('查看告警详情:', alert)
}

const initCharts = () => {
  // Agent在线状态图表
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    chartInstance.setOption({
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['在线', '离线']
      },
      xAxis: {
        type: 'category',
        data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          name: '在线',
          type: 'line',
          data: [8, 9, 10, 10, 9, 8, 10]
        },
        {
          name: '离线',
          type: 'line',
          data: [2, 1, 0, 0, 1, 2, 0]
        }
      ]
    })
  }

  // 告警统计图表
  if (alertChartRef.value) {
    alertChartInstance = echarts.init(alertChartRef.value)
    alertChartInstance.setOption({
      tooltip: {
        trigger: 'item'
      },
      legend: {
        orient: 'vertical',
        left: 'left'
      },
      series: [
        {
          name: '告警等级',
          type: 'pie',
          radius: '60%',
          data: [
            { value: 3, name: '高危', itemStyle: { color: '#F56C6C' } },
            { value: 2, name: '中危', itemStyle: { color: '#E6A23C' } },
            { value: 5, name: '低危', itemStyle: { color: '#909399' } }
          ],
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    })
  }
}

onMounted(() => {
  initCharts()

  // 响应式调整图表大小
  window.addEventListener('resize', () => {
    chartInstance?.resize()
    alertChartInstance?.resize()
  })
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', () => {
    chartInstance?.resize()
    alertChartInstance?.resize()
  })
  chartInstance?.dispose()
  alertChartInstance?.dispose()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 60px;
  border-radius: 10px;
}

.stat-icon.agent {
  background-color: #409EFF;
  color: white;
}

.stat-icon.online {
  background-color: #67C23A;
  color: white;
}

.stat-icon.alert {
  background-color: #F56C6C;
  color: white;
}

.stat-icon.baseline {
  background-color: #E6A23C;
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.content-row {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
