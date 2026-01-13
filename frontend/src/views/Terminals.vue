<template>
  <div class="terminals">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>终端列表</span>
          <el-button type="primary" size="small" @click="loadData">刷新</el-button>
        </div>
      </template>
      
      <el-table :data="terminals" stripe v-loading="loading">
        <el-table-column prop="agentId" label="Agent ID" />
        <el-table-column prop="hostname" label="主机名" />
        <el-table-column prop="ipAddress" label="IP地址" />
        <el-table-column prop="macAddress" label="MAC地址" />
        <el-table-column prop="osType" label="操作系统" />
        <el-table-column prop="lastHeartbeat" label="最后心跳" :formatter="formatTime" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'ONLINE' ? 'success' : 'danger'" size="small">
              {{ row.status === 'ONLINE' ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetail(row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-if="terminals.length > 0"
        class="pagination"
        background
        layout="total, prev, pager, next"
        :total="terminals.length"
        :page-size="20"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const router = useRouter()
const terminals = ref([])
const loading = ref(false)

const formatTime = (row) => {
  if (!row) return '-'
  return new Date(row).toLocaleString('zh-CN')
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await api.getTerminals()
    if (res.code === 200) {
      terminals.value = res.data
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

const viewDetail = (row) => {
  router.push(`/terminals/${row.agentId}`)
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.terminals {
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
