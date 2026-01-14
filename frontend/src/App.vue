<template>
  <el-container class="layout-container">
    <el-header class="header">
      <div class="logo">
        <el-icon :size="24"><Monitor /></el-icon>
        <span>终端一体化安全监控系统</span>
      </div>
      <div class="user-info">
        <el-avatar :size="32" icon="el-icon-user-solid"></el-avatar>
        <span>管理员</span>
      </div>
    </el-header>
    
    <el-container>
      <el-aside width="200px" class="aside">
        <el-menu
          :default-active="currentRoute"
          router
          background-color="#545c64"
          text-color="#fff"
          active-text-color="#ffd04b"
        >
          <el-menu-item index="/">
            <el-icon><Odometer /></el-icon>
            <span>监控面板</span>
          </el-menu-item>
          <el-menu-item index="/terminals">
            <el-icon><Monitor /></el-icon>
            <span>终端管理</span>
          </el-menu-item>
          <el-menu-item index="/network">
            <el-icon><Connection /></el-icon>
            <span>网络拓扑</span>
          </el-menu-item>
          <el-menu-item index="/security">
            <el-icon><Lock /></el-icon>
            <span>安全基线</span>
          </el-menu-item>
          <el-menu-item index="/alerts">
            <el-icon><Bell /></el-icon>
            <span>告警管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const currentRoute = computed(() => route.path)
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.header {
  background-color: #545c64;
  color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.header .logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: bold;
}

.header .user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.aside {
  background-color: #545c64;
}

.main {
  background-color: #f0f2f5;
  padding: 20px;
}
</style>
