<template>
  <div class="alert-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>告警管理</span>
          <div>
            <el-button type="danger" @click="handleBatchHandle" :disabled="selectedAlerts.length === 0">
              <el-icon><Check /></el-icon>
              批量处理
            </el-button>
            <el-button @click="fetchAlerts">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>

      <!-- 搜索栏 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="Agent">
          <el-select v-model="searchForm.agent_id" placeholder="全部Agent" clearable filterable>
            <el-option
              v-for="agent in agentList"
              :key="agent.agent_id"
              :label="agent.hostname"
              :value="agent.agent_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="等级">
          <el-select v-model="searchForm.level" placeholder="全部等级" clearable>
            <el-option label="高危" value="HIGH" />
            <el-option label="中危" value="MEDIUM" />
            <el-option label="低危" value="LOW" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable>
            <el-option label="未处理" value="UNHANDLED" />
            <el-option label="已处理" value="HANDLED" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="dateRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 统计信息 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="6">
          <el-statistic title="总告警数" :value="stats.total" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="高危告警" :value="stats.high">
            <template #suffix>
              <el-tag type="danger" size="small">高危</el-tag>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="中危告警" :value="stats.medium">
            <template #suffix>
              <el-tag type="warning" size="small">中危</el-tag>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="未处理" :value="stats.unhandled">
            <template #suffix>
              <el-tag type="info" size="small">未处理</el-tag>
            </template>
          </el-statistic>
        </el-col>
      </el-row>

      <!-- 表格 -->
      <el-table
        v-loading="loading"
        :data="alertList"
        style="width: 100%"
        stripe
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="level" label="等级" width="100">
          <template #default="{ row }">
            <el-tag :type="getAlertLevelType(row.level)">
              {{ getAlertLevelText(row.level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="agent_id" label="Agent" width="150" />
        <el-table-column prop="type" label="告警类型" width="150" />
        <el-table-column prop="message" label="告警内容" min-width="300" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'HANDLED' ? 'success' : 'danger'">
              {{ row.status === 'HANDLED' ? '已处理' : '未处理' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="告警时间" width="180" />
        <el-table-column prop="handled_at" label="处理时间" width="180" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              <el-icon><View /></el-icon>
              查看
            </el-button>
            <el-button
              v-if="row.status === 'UNHANDLED'"
              type="success"
              link
              @click="handleHandle(row)"
            >
              <el-icon><Check /></el-icon>
              处理
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        style="margin-top: 20px; justify-content: center"
        @size-change="fetchAlerts"
        @current-change="fetchAlerts"
      />
    </el-card>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="告警详情"
      width="700px"
    >
      <el-descriptions v-if="currentAlert" :column="2" border>
        <el-descriptions-item label="告警ID">{{ currentAlert.id }}</el-descriptions-item>
        <el-descriptions-item label="Agent">{{ currentAlert.agent_id }}</el-descriptions-item>
        <el-descriptions-item label="等级">
          <el-tag :type="getAlertLevelType(currentAlert.level)">
            {{ getAlertLevelText(currentAlert.level) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="类型">{{ currentAlert.type }}</el-descriptions-item>
        <el-descriptions-item label="状态" :span="2">
          <el-tag :type="currentAlert.status === 'HANDLED' ? 'success' : 'danger'">
            {{ currentAlert.status === 'HANDLED' ? '已处理' : '未处理' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="告警内容" :span="2">
          {{ currentAlert.message }}
        </el-descriptions-item>
        <el-descriptions-item label="详细描述" :span="2">
          {{ currentAlert.description }}
        </el-descriptions-item>
        <el-descriptions-item label="告警时间">{{ currentAlert.created_at }}</el-descriptions-item>
        <el-descriptions-item label="处理时间">{{ currentAlert.handled_at || '-' }}</el-descriptions-item>
        <el-descriptions-item label="处理结果" :span="2">
          {{ currentAlert.handle_result || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button
          v-if="currentAlert && currentAlert.status === 'UNHANDLED'"
          type="primary"
          @click="handleHandle(currentAlert)"
        >
          标记为已处理
        </el-button>
      </template>
    </el-dialog>

    <!-- 处理告警对话框 -->
    <el-dialog
      v-model="handleDialogVisible"
      title="处理告警"
      width="500px"
    >
      <el-form label-width="100px">
        <el-form-item label="告警内容">
          <el-input
            v-model="handleForm.message"
            type="textarea"
            :rows="2"
            disabled
          />
        </el-form-item>
        <el-form-item label="处理结果">
          <el-input
            v-model="handleForm.result"
            type="textarea"
            :rows="4"
            placeholder="请输入处理结果或备注"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmHandle">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAgentList } from '@/api/agent'

const route = useRoute()

const loading = ref(false)
const alertList = ref([])
const agentList = ref([])
const selectedAlerts = ref([])

const searchForm = reactive({
  agent_id: '',
  level: '',
  status: '',
  start_time: '',
  end_time: ''
})

const dateRange = ref([])

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const stats = ref({
  total: 0,
  high: 0,
  medium: 0,
  low: 0,
  unhandled: 0
})

// 详情对话框
const detailDialogVisible = ref(false)
const currentAlert = ref(null)

// 处理对话框
const handleDialogVisible = ref(false)
const handleForm = reactive({
  id: null,
  message: '',
  result: ''
})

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
    HIGH: '高危',
    MEDIUM: '中危',
    LOW: '低危'
  }
  return map[level] || level
}

const fetchAlerts = async () => {
  loading.value = true
  try {
    // 模拟数据
    const mockData = [
      {
        id: 1,
        agent_id: 'agent-001',
        level: 'HIGH',
        type: '未授权连接',
        message: '发现未授权的外部连接: 203.0.113.50:54323',
        description: 'Agent检测到来自未知IP的连接，可能是未授权访问',
        status: 'UNHANDLED',
        created_at: '2026-01-13 21:30:00',
        handled_at: null,
        handle_result: null
      },
      {
        id: 2,
        agent_id: 'agent-002',
        level: 'MEDIUM',
        type: 'CPU使用过高',
        message: '进程mysql占用CPU过高: 85.2%',
        description: 'MySQL进程CPU使用率超过阈值80%',
        status: 'UNHANDLED',
        created_at: '2026-01-13 21:25:00',
        handled_at: null,
        handle_result: null
      },
      {
        id: 3,
        agent_id: 'agent-003',
        level: 'LOW',
        type: '基线检查失败',
        message: '系统补丁版本过低',
        description: '系统补丁版本不是最新版本，存在安全隐患',
        status: 'HANDLED',
        created_at: '2026-01-13 21:20:00',
        handled_at: '2026-01-13 21:22:00',
        handle_result: '已安排更新补丁'
      },
      {
        id: 4,
        agent_id: 'agent-001',
        level: 'HIGH',
        type: '异常流量',
        message: '检测到异常的出站流量',
        description: 'Agent检测到异常的大量出站流量，可能是数据泄露',
        status: 'UNHANDLED',
        created_at: '2026-01-13 21:15:00',
        handled_at: null,
        handle_result: null
      },
      {
        id: 5,
        agent_id: 'agent-002',
        level: 'MEDIUM',
        type: '开放端口过多',
        message: '开放端口数量超过阈值',
        description: 'Agent开放了15个端口，超过建议阈值10个',
        status: 'HANDLED',
        created_at: '2026-01-13 21:10:00',
        handled_at: '2026-01-13 21:12:00',
        handle_result: '已审核端口列表，均为正常业务端口'
      },
      {
        id: 6,
        agent_id: 'local-agent-001',
        level: 'LOW',
        type: '进程异常',
        message: '发现异常进程: unknown-process',
        description: '检测到未知进程运行',
        status: 'UNHANDLED',
        created_at: '2026-01-13 21:05:00',
        handled_at: null,
        handle_result: null
      }
    ]

    alertList.value = mockData
    pagination.total = mockData.length

    // 更新统计
    stats.value = {
      total: mockData.length,
      high: mockData.filter(a => a.level === 'HIGH').length,
      medium: mockData.filter(a => a.level === 'MEDIUM').length,
      low: mockData.filter(a => a.level === 'LOW').length,
      unhandled: mockData.filter(a => a.status === 'UNHANDLED').length
    }

    // 处理路由参数
    if (route.query.agent_id) {
      searchForm.agent_id = route.query.agent_id
    }

  } catch (error) {
    console.error('获取告警列表失败:', error)
    ElMessage.error('获取告警列表失败')
  } finally {
    loading.value = false
  }
}

const fetchAgents = async () => {
  try {
    const res = await getAgentList()
    // 模拟数据
    agentList.value = [
      { agent_id: 'agent-001', hostname: 'server-01', status: 'ONLINE' },
      { agent_id: 'agent-002', hostname: 'server-02', status: 'ONLINE' },
      { agent_id: 'local-agent-001', hostname: 'localhost', status: 'ONLINE' }
    ]
  } catch (error) {
    console.error('获取Agent列表失败:', error)
  }
}

const handleSearch = () => {
  if (dateRange.value && dateRange.value.length === 2) {
    searchForm.start_time = dateRange.value[0]
    searchForm.end_time = dateRange.value[1]
  }
  pagination.page = 1
  fetchAlerts()
}

const handleReset = () => {
  searchForm.agent_id = ''
  searchForm.level = ''
  searchForm.status = ''
  searchForm.start_time = ''
  searchForm.end_time = ''
  dateRange.value = []
  fetchAlerts()
}

const handleSelectionChange = (selection) => {
  selectedAlerts.value = selection
}

const viewDetail = (row) => {
  currentAlert.value = row
  detailDialogVisible.value = true
}

const handleHandle = (row) => {
  handleForm.id = row.id
  handleForm.message = row.message
  handleForm.result = ''
  handleDialogVisible.value = true
}

const confirmHandle = async () => {
  try {
    if (!handleForm.result) {
      ElMessage.warning('请输入处理结果')
      return
    }

    // 模拟处理
    ElMessage.success('处理成功')
    handleDialogVisible.value = false
    detailDialogVisible.value = false
    fetchAlerts()

  } catch (error) {
    console.error('处理失败:', error)
    ElMessage.error('处理失败')
  }
}

const handleBatchHandle = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要批量处理选中的 ${selectedAlerts.value.length} 条告警吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // 模拟批量处理
    ElMessage.success(`成功处理 ${selectedAlerts.value.length} 条告警`)
    fetchAlerts()

  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量处理失败:', error)
    }
  }
}

onMounted(() => {
  fetchAlerts()
  fetchAgents()
})
</script>

<style scoped>
.alert-list {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}
</style>
