<template>
  <div class="alerts">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>告警管理</span>
          <el-button type="primary" size="small" @click="loadData">刷新</el-button>
        </div>
      </template>
      
      <el-table :data="alerts" stripe v-loading="loading">
        <el-table-column prop="alertType" label="告警类型" width="150" />
        <el-table-column prop="severity" label="严重性" width="100">
          <template #default="{ row }">
            <el-tag :type="getSeverityType(row.severity)" size="small">{{ row.severity }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" width="200" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="agentId" label="Agent ID" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="180" :formatter="formatTime" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'OPEN'"
              type="primary"
              size="small"
              @click="resolveAlert(row)"
            >
              解决
            </el-button>
            <el-button type="text" size="small" @click="viewAlert(row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-if="alerts.length > 0"
        class="pagination"
        background
        layout="total, prev, pager, next"
        :total="alerts.length"
        :page-size="20"
      />
    </el-card>
    
    <!-- 解决告警对话框 -->
    <el-dialog v-model="resolveDialogVisible" title="解决告警" width="500px">
      <el-form :model="resolveForm">
        <el-form-item label="解决说明">
          <el-input
            v-model="resolveForm.note"
            type="textarea"
            :rows="4"
            placeholder="请输入解决说明"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resolveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmResolve">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/api'

const alerts = ref([])
const loading = ref(false)
const resolveDialogVisible = ref(false)
const currentAlert = ref(null)
const resolveForm = ref({
  note: ''
})

const formatTime = (row) => {
  if (!row) return '-'
  return new Date(row.createTime).toLocaleString('zh-CN')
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

const loadData = async () => {
  loading.value = true
  try {
    const res = await api.getAllAlerts()
    if (res.code === 200) {
      alerts.value = res.data
      ElMessage.success('数据加载成功')
    } else {
      ElMessage.error('加载失败: ' + res.message)
    }
  } catch (error) {
    console.error('加载失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const resolveAlert = (alert) => {
  currentAlert.value = alert
  resolveForm.value.note = ''
  resolveDialogVisible.value = true
}

const confirmResolve = async () => {
  if (!resolveForm.value.note) {
    ElMessage.warning('请输入解决说明')
    return
  }
  
  try {
    const res = await api.resolveAlert(currentAlert.value.id, resolveForm.value.note)
    if (res.code === 200) {
      ElMessage.success('告警已解决')
      resolveDialogVisible.value = false
      loadData()
    } else {
      ElMessage.error('解决失败: ' + res.message)
    }
  } catch (error) {
    console.error('解决失败:', error)
    ElMessage.error('解决告警失败')
  }
}

const viewAlert = (alert) => {
  ElMessageBox.alert(
    `
    <p><strong>告警类型:</strong> ${alert.alertType}</p>
    <p><strong>严重性:</strong> ${alert.severity}</p>
    <p><strong>标题:</strong> ${alert.title}</p>
    <p><strong>描述:</strong> ${alert.description}</p>
    <p><strong>详情:</strong> <pre>${JSON.stringify(JSON.parse(alert.details || '{}'), null, 2)}</pre></p>
    `,
    '告警详情',
    {
      dangerouslyUseHTMLString: true,
      customClass: 'alert-detail-dialog'
    }
  )
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.alerts {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  text-align: center;
}
</style>

<style>
.alert-detail-dialog {
  width: 800px;
}

.alert-detail-dialog pre {
  background-color: #f5f7fa;
  padding: 10px;
  border-radius: 4px;
  max-height: 400px;
  overflow: auto;
}
</style>
