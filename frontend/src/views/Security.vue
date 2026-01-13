<template>
  <div class="security">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>安全基线检查结果</span>
          <el-select v-model="selectedAgent" placeholder="选择终端" @change="loadBaseline">
            <el-option
              v-for="agent in agents"
              :key="agent.agentId"
              :label="`${agent.hostname} (${agent.ipAddress})`"
              :value="agent.agentId"
            />
          </el-select>
        </div>
      </template>
      
      <el-table :data="baselineList" stripe v-loading="loading">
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
        <el-table-column prop="checkTime" label="检查时间" width="180" :formatter="formatTime" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const agents = ref([])
const selectedAgent = ref('')
const baselineList = ref([])
const loading = ref(false)

const formatTime = (row) => {
  if (!row) return '-'
  return new Date(row.checkTime).toLocaleString('zh-CN')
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

const loadAgents = async () => {
  try {
    const res = await api.getOnlineTerminals()
    if (res.code === 200) {
      agents.value = res.data
    }
  } catch (error) {
    console.error('加载终端列表失败:', error)
  }
}

const loadBaseline = async () => {
  if (!selectedAgent.value) return
  
  loading.value = true
  try {
    const res = await api.getSecurityBaseline(selectedAgent.value)
    if (res.code === 200) {
      baselineList.value = res.data
    } else {
      ElMessage.error('加载失败: ' + res.message)
    }
  } catch (error) {
    console.error('加载安全基线失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadAgents()
})
</script>

<style scoped>
.security {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
