<template>
  <div class="baseline-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>安全基线管理</span>
          <div>
            <el-button type="primary" @click="showAddDialog">
              <el-icon><Plus /></el-icon>
              新增基线规则
            </el-button>
            <el-button @click="fetchBaselines">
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
        <el-form-item label="检查项">
          <el-input
            v-model="searchForm.check_item"
            placeholder="请输入检查项名称"
            clearable
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="通过" value="PASS" />
            <el-option label="失败" value="FAIL" />
            <el-option label="警告" value="WARNING" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table
        v-loading="loading"
        :data="baselineList"
        style="width: 100%"
        stripe
      >
        <el-table-column prop="agent_id" label="Agent" width="150" />
        <el-table-column prop="check_item" label="检查项" width="200" />
        <el-table-column prop="description" label="检查描述" min-width="250" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getBaselineStatusType(row.status)">
              {{ getBaselineStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="expected" label="期望值" width="150" />
        <el-table-column prop="actual" label="实际值" width="150" />
        <el-table-column prop="check_time" label="检查时间" width="180" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              <el-icon><View /></el-icon>
              详情
            </el-button>
            <el-button type="primary" link @click="handleEdit(row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">
              <el-icon><Delete /></el-icon>
              删除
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
        @size-change="fetchBaselines"
        @current-change="fetchBaselines"
      />
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="handleDialogClose"
    >
      <el-form
        ref="baselineFormRef"
        :model="baselineForm"
        :rules="baselineRules"
        label-width="120px"
      >
        <el-form-item label="检查项" prop="check_item">
          <el-input v-model="baselineForm.check_item" placeholder="请输入检查项名称" />
        </el-form-item>
        <el-form-item label="检查描述" prop="description">
          <el-input
            v-model="baselineForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入检查描述"
          />
        </el-form-item>
        <el-form-item label="检查类型" prop="check_type">
          <el-select v-model="baselineForm.check_type" placeholder="请选择检查类型">
            <el-option label="端口检查" value="PORT" />
            <el-option label="进程检查" value="PROCESS" />
            <el-option label="软件检查" value="PACKAGE" />
            <el-option label="配置检查" value="CONFIG" />
            <el-option label="服务检查" value="SERVICE" />
          </el-select>
        </el-form-item>
        <el-form-item label="期望值" prop="expected">
          <el-input v-model="baselineForm.expected" placeholder="请输入期望值" />
        </el-form-item>
        <el-form-item label="严重等级" prop="severity">
          <el-select v-model="baselineForm.severity" placeholder="请选择严重等级">
            <el-option label="高危" value="HIGH" />
            <el-option label="中危" value="MEDIUM" />
            <el-option label="低危" value="LOW" />
          </el-select>
        </el-form-item>
        <el-form-item label="适用Agent" prop="apply_to_all">
          <el-checkbox v-model="baselineForm.apply_to_all">应用到所有Agent</el-checkbox>
        </el-form-item>
        <el-form-item v-if="!baselineForm.apply_to_all" label="选择Agent" prop="agent_ids">
          <el-select v-model="baselineForm.agent_ids" multiple placeholder="请选择Agent">
            <el-option
              v-for="agent in agentList"
              :key="agent.agent_id"
              :label="agent.hostname"
              :value="agent.agent_id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAgentList } from '@/api/agent'

const loading = ref(false)
const baselineList = ref([])
const agentList = ref([])

const searchForm = reactive({
  agent_id: '',
  check_item: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增基线规则')
const baselineFormRef = ref(null)
const baselineForm = reactive({
  check_item: '',
  description: '',
  check_type: '',
  expected: '',
  severity: 'MEDIUM',
  apply_to_all: true,
  agent_ids: []
})

const baselineRules = {
  check_item: [
    { required: true, message: '请输入检查项名称', trigger: 'blur' }
  ],
  description: [
    { required: true, message: '请输入检查描述', trigger: 'blur' }
  ],
  check_type: [
    { required: true, message: '请选择检查类型', trigger: 'change' }
  ],
  expected: [
    { required: true, message: '请输入期望值', trigger: 'blur' }
  ],
  severity: [
    { required: true, message: '请选择严重等级', trigger: 'change' }
  ]
}

const getBaselineStatusType = (status) => {
  const map = {
    PASS: 'success',
    FAIL: 'danger',
    WARNING: 'warning'
  }
  return map[status] || 'info'
}

const getBaselineStatusText = (status) => {
  const map = {
    PASS: '通过',
    FAIL: '失败',
    WARNING: '警告'
  }
  return map[status] || status
}

const fetchBaselines = async () => {
  loading.value = true
  try {
    // 模拟数据
    const mockData = [
      {
        id: 1,
        agent_id: 'agent-001',
        check_item: 'SSH端口检查',
        description: '检查SSH服务是否仅监听指定端口',
        status: 'PASS',
        expected: '22',
        actual: '22',
        check_time: '2026-01-13 21:30:00'
      },
      {
        id: 2,
        agent_id: 'agent-001',
        check_item: '防火墙状态检查',
        description: '检查防火墙服务是否正常运行',
        status: 'FAIL',
        expected: 'active',
        actual: 'inactive',
        check_time: '2026-01-13 21:30:00'
      },
      {
        id: 3,
        agent_id: 'agent-002',
        check_item: '系统补丁检查',
        description: '检查系统补丁是否为最新版本',
        status: 'WARNING',
        expected: '2024-01-15',
        actual: '2024-01-10',
        check_time: '2026-01-13 21:28:00'
      },
      {
        id: 4,
        agent_id: 'agent-002',
        check_item: '未授权服务检查',
        description: '检查是否存在未授权的服务运行',
        status: 'PASS',
        expected: 'none',
        actual: 'none',
        check_time: '2026-01-13 21:28:00'
      },
      {
        id: 5,
        agent_id: 'local-agent-001',
        check_item: '敏感文件权限检查',
        description: '检查/etc/passwd文件权限是否正确',
        status: 'PASS',
        expected: '644',
        actual: '644',
        check_time: '2026-01-13 21:35:00'
      }
    ]

    baselineList.value = mockData
    pagination.total = mockData.length

  } catch (error) {
    console.error('获取基线列表失败:', error)
    ElMessage.error('获取基线列表失败')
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
  pagination.page = 1
  fetchBaselines()
}

const handleReset = () => {
  searchForm.agent_id = ''
  searchForm.check_item = ''
  searchForm.status = ''
  fetchBaselines()
}

const showAddDialog = () => {
  dialogTitle.value = '新增基线规则'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogTitle.value = '编辑基线规则'
  Object.assign(baselineForm, row)
  dialogVisible.value = true
}

const viewDetail = (row) => {
  ElMessageBox.alert(`
    <div style="line-height: 2;">
      <p><strong>Agent:</strong> ${row.agent_id}</p>
      <p><strong>检查项:</strong> ${row.check_item}</p>
      <p><strong>检查描述:</strong> ${row.description}</p>
      <p><strong>状态:</strong> ${getBaselineStatusText(row.status)}</p>
      <p><strong>期望值:</strong> ${row.expected}</p>
      <p><strong>实际值:</strong> ${row.actual}</p>
      <p><strong>检查时间:</strong> ${row.check_time}</p>
    </div>
  `, '基线检查详情', {
    dangerouslyUseHTMLString: true,
    confirmButtonText: '关闭'
  })
}

const handleSubmit = async () => {
  try {
    await baselineFormRef.value.validate()

    // 模拟提交
    ElMessage.success(dialogTitle.value === '新增基线规则' ? '新增成功' : '修改成功')
    dialogVisible.value = false
    fetchBaselines()

  } catch (error) {
    if (error !== false) {
      console.error('提交失败:', error)
    }
  }
}

const handleDialogClose = () => {
  baselineFormRef.value?.resetFields()
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除基线规则 "${row.check_item}" 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // 模拟删除
    ElMessage.success('删除成功')
    fetchBaselines()

  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchBaselines()
  fetchAgents()
})
</script>

<style scoped>
.baseline-list {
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
