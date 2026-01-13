<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon total">
            <el-icon :size="40"><Monitor /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.total || 0 }}</div>
            <div class="stat-label">终端总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon online">
            <el-icon :size="40"><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.online || 0 }}</div>
            <div class="stat-label">在线终端</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon offline">
            <el-icon :size="40"><CircleClose /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.offline || 0 }}</div>
            <div class="stat-label">离线终端</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon warning">
            <el-icon :size="40"><Warning /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.openAlerts || 0 }}</div>
            <div class="stat-label">未解决告警</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>在线终端列表</span>
            </div>
          </template>
          <el-table :data="onlineTerminals" stripe>
            <el-table-column prop="hostname" label="主机名" />
            <el-table-column prop="ipAddress" label="IP地址" />
            <el-table-column prop="osType" label="操作系统" />
            <el-table-column prop="lastHeartbeat" label="最后心跳" :formatter="formatTime" />
            <el-table-column label="状态">
              <template #default="{ row }">
                <el-tag :type="row.status === 'ONLINE' ? 'success' : 'danger'" size="small">
                  {{ row.status === 'ONLINE' ? '在线' : '离线' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最新告警</span>
              <el-button type="text" @click="$router.push('/alerts')">查看全部</el-button>
            </div>
          </template>
          <el-timeline>
            <el-timeline-item
              v-for="alert in recentAlerts.slice(0, 5)"
              :key="alert.id"
              :timestamp="alert.createTime"
              :type="getAlertType(alert.severity)"
            >
              <div class="alert-item">
                <div class="alert-title">{{ alert.title }}</div>
                <div class="alert-desc">{{ alert.description }}</div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/api'

const statistics = ref({})
const onlineTerminals = ref([])
const recentAlerts = ref([])

const formatTime = (row) => {
  if (!row) return '-'
  return new Date(row).toLocaleString('zh-CN')
}

const getAlertType = (severity) => {
  switch (severity) {
    case 'high': return 'danger'
    case 'medium': return 'warning'
    case 'low': return 'info'
    default: return 'primary'
  }
}

const loadData = async () => {
  try {
    // 加载统计信息
    const statsRes = await api.getStatistics()
    if (statsRes.code === 200) {
      statistics.value = statsRes.data
    }
    
    // 加载在线终端
    const terminalsRes = await api.getOnlineTerminals()
    if (terminalsRes.code === 200) {
      onlineTerminals.value = terminalsRes.data
    }
    
    // 加载告警
    const alertsRes = await api.getOpenAlerts()
    if (alertsRes.code === 200) {
      recentAlerts.value = alertsRes.data
    }
  } catch (error) {
    console.error('加载数据失败:', error)
  }
}

onMounted(() => {
  loadData()
  // 定时刷新
  setInterval(loadData, 30000)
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
  display: flex;
  align-items: center;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
}

.stat-icon.total {
  background-color: #409eff;
  color: #fff;
}

.stat-icon.online {
  background-color: #67c23a;
  color: #fff;
}

.stat-icon.offline {
  background-color: #f56c6c;
  color: #fff;
}

.stat-icon.warning {
  background-color: #e6a23c;
  color: #fff;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.content-row {
  margin-top: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.alert-item {
  padding: 5px 0;
}

.alert-title {
  font-weight: bold;
  margin-bottom: 5px;
}

.alert-desc {
  color: #606266;
  font-size: 12px;
}
</style>
