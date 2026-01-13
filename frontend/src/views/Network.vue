<template>
  <div class="network">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>网络拓扑</span>
          <el-select v-model="selectedAgent" placeholder="选择终端" @change="loadTopology">
            <el-option
              v-for="agent in agents"
              :key="agent.agentId"
              :label="`${agent.hostname} (${agent.ipAddress})`"
              :value="agent.agentId"
            />
          </el-select>
        </div>
      </template>
      
      <div v-if="topology" class="topology-container">
        <div ref="topologyChart" class="topology-chart"></div>
      </div>
      <el-empty v-else description="请选择终端查看网络拓扑" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { api } from '@/api'
import * as echarts from 'echarts'

const agents = ref([])
const selectedAgent = ref('')
const topology = ref(null)
const topologyChart = ref(null)
let chart = null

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

const loadTopology = async () => {
  if (!selectedAgent.value) return
  
  try {
    const res = await api.getNetworkTopology(selectedAgent.value)
    if (res.code === 200) {
      topology.value = res.data
      nextTick(() => {
        renderChart()
      })
    } else {
      ElMessage.error('加载网络拓扑失败: ' + res.message)
    }
  } catch (error) {
    console.error('加载网络拓扑失败:', error)
    ElMessage.error('加载网络拓扑失败')
  }
}

const renderChart = () => {
  if (!topologyChart.value || !topology.value) return
  
  if (chart) {
    chart.dispose()
  }
  
  chart = echarts.init(topologyChart.value)
  
  const nodes = JSON.parse(topology.value.nodes || '[]')
  const links = JSON.parse(topology.value.links || '[]')
  
  const option = {
    title: {
      text: '网络拓扑图',
      left: 'center'
    },
    tooltip: {},
    animationDurationUpdate: 1500,
    animationEasingUpdate: 'quinticInOut',
    series: [
      {
        type: 'graph',
        layout: 'force',
        symbolSize: 50,
        roam: true,
        label: {
          show: true,
          formatter: '{b}'
        },
        edgeSymbol: ['circle', 'arrow'],
        edgeSymbolSize: [4, 10],
        edgeLabel: {
          fontSize: 20
        },
        data: nodes.map(node => ({
          name: node.label,
          id: node.id,
          category: node.type,
          itemStyle: {
            color: node.type === 'local' ? '#409eff' : '#67c23a'
          }
        })),
        links: links.map(link => ({
          source: link.source,
          target: link.target,
          lineStyle: {
            width: 2,
            curveness: 0.2
          }
        })),
        categories: [
          { name: '本地' },
          { name: '远程' }
        ],
        force: {
          repulsion: 300,
          edgeLength: 100
        }
      }
    ]
  }
  
  chart.setOption(option)
  
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

onMounted(() => {
  loadAgents()
})
</script>

<style scoped>
.network {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.topology-container {
  width: 100%;
  height: 600px;
}

.topology-chart {
  width: 100%;
  height: 100%;
}
</style>
