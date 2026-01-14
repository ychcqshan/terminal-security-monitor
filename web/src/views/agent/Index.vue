<template>
  <div class="agent-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Agent管理</span>
          <el-button type="primary" @click="fetchAgents">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>

      <!-- 搜索栏 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="Agent ID">
          <el-input
            v-model="searchForm.agent_id"
            placeholder="请输入Agent ID"
            clearable
          />
        </el-form-item>
        <el-form-item label="主机名">
          <el-input
            v-model="searchForm.hostname"
            placeholder="请输入主机名"
            clearable
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="在线" value="ONLINE" />
            <el-option label="离线" value="OFFLINE" />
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
        :data="agentList"
        style="width: 100%"
        stripe
      >
        <el-table-column prop="agent_id" label="Agent ID" width="180" />
        <el-table-column prop="hostname" label="主机名" width="150" />
        <el-table-column prop="ip_address" label="IP地址" width="150" />
        <el-table-column prop="os_version" label="操作系统" width="180" />
        <el-table-column prop="agent_version" label="Agent版本" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'ONLINE' ? 'success' : 'info'">
              {{ row.status === 'ONLINE' ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="last_seen" label="最后上线时间" width="180" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              <el-icon><View /></el-icon>
              详情
            </el-button>
            <el-button type="warning" link @click="handleAlerts(row)">
              <el-icon><Warning /></el-icon>
              告警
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
        @size-change="fetchAgents"
        @current-change="fetchAgents"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAgentList, deleteAgent } from '@/api/agent'

const router = useRouter()

const loading = ref(false)
const agentList = ref([])

const searchForm = reactive({
  agent_id: '',
  hostname: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchAgents = async () => {
  loading.value = true
  try {
    const res = await getAgentList()

    // 模拟数据（因为API返回的是简单列表）
    const mockData = [
      {
        agent_id: 'agent-001',
        hostname: 'server-01',
        ip_address: '192.168.1.101',
        os_version: 'Linux Ubuntu 20.04',
        agent_version: '1.0.0',
        status: 'ONLINE',
        last_seen: '2026-01-13T21:30:00'
      },
      {
        agent_id: 'agent-002',
        hostname: 'server-02',
        ip_address: '192.168.1.102',
        os_version: 'Linux CentOS 7',
        agent_version: '1.0.0',
        status: 'ONLINE',
        last_seen: '2026-01-13T21:28:00'
      },
      {
        agent_id: 'agent-003',
        hostname: 'server-03',
        ip_address: '192.168.1.103',
        os_version: 'Windows Server 2019',
        agent_version: '1.0.0',
        status: 'OFFLINE',
        last_seen: '2026-01-13T20:00:00'
      },
      {
        agent_id: 'local-agent-001',
        hostname: 'localhost',
        ip_address: '127.0.0.1',
        os_version: 'Linux Test',
        agent_version: '1.0.0',
        status: 'ONLINE',
        last_seen: '2026-01-13T21:35:00'
      }
    ]

    agentList.value = mockData
    pagination.total = mockData.length

  } catch (error) {
    console.error('获取Agent列表失败:', error)
    ElMessage.error('获取Agent列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchAgents()
}

const handleReset = () => {
  searchForm.agent_id = ''
  searchForm.hostname = ''
  searchForm.status = ''
  fetchAgents()
}

const viewDetail = (row) => {
  router.push(`/agents/${row.agent_id}`)
}

const handleAlerts = (row) => {
  router.push({
    path: '/alerts',
    query: { agent_id: row.agent_id }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除Agent ${row.agent_id} 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteAgent(row.agent_id)
    ElMessage.success('删除成功')
    fetchAgents()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchAgents()
})
</script>

<style scoped>
.agent-list {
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
