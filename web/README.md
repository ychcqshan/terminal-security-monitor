# 终端安全监控系统 - Web管理界面

## 📋 功能概述

完整的Web管理界面，包含以下功能模块：

### 1. 登录界面
- 用户登录认证
- 表单验证
- 默认账号: `admin / admin123`

### 2. 主布局
- 响应式侧边栏导航
- 可折叠菜单
- 用户信息展示
- 面包屑导航

### 3. 首页（Dashboard）
- 数据统计卡片（Agent总数、在线数、告警数、基线检查数）
- Agent在线状态趋势图
- 告警等级分布饼图
- 最近告警列表

### 4. Agent管理
- Agent列表展示
- 搜索和筛选（Agent ID、主机名、状态）
- Agent详细信息
- 删除Agent

### 5. Agent详情
- Agent基本信息
- **进程信息**: 进程列表、CPU/内存使用、进程状态
- **开放端口**: 端口列表、监听地址、关联进程
- **安装软件**: 软件列表、版本、安装日期
- **网络连接**: 连接列表、本地/远程地址、连接状态
- **网络拓扑图**: ECharts绘制的网络连接关系图
- **流量统计**: 入站/出站流量趋势图

### 6. 基线管理
- 基线检查结果列表
- 新增基线规则
- 编辑基线规则
- 删除基线规则
- 查看基线详情
- 搜索和筛选

### 7. 告警管理
- 告警列表展示
- 告警统计（总数、高危、中危、未处理）
- 告警等级筛选
- 告警状态筛选
- 查看告警详情
- 处理告警（单条/批量）
- 时间范围筛选

---

## 🚀 快速开始

### 前置要求

- Node.js 16+ 或更高版本
- npm 或 yarn

### 安装依赖

```bash
cd terminal-security-monitor/web
npm install
```

### 开发模式启动

```bash
npm run dev
```

访问: http://localhost:3000

### 生产构建

```bash
npm run build
```

构建产物在 `dist/` 目录

### 预览生产构建

```bash
npm run preview
```

---

## 📁 项目结构

```
web/
├── src/
│   ├── api/              # API接口
│   │   ├── agent.js      # Agent相关接口
│   │   ├── alert.js      # 告警相关接口
│   │   ├── auth.js       # 认证相关接口
│   │   └── baseline.js   # 基线相关接口
│   ├── assets/           # 静态资源
│   ├── components/       # 公共组件
│   ├── router/           # 路由配置
│   │   └── index.js
│   ├── store/            # 状态管理
│   │   └── user.js       # 用户状态
│   ├── utils/            # 工具函数
│   │   ├── auth.js       # 认证工具
│   │   └── request.js    # HTTP请求封装
│   ├── views/            # 页面组件
│   │   ├── 404.vue       # 404页面
│   │   ├── Dashboard.vue # 首页
│   │   ├── Login.vue     # 登录页
│   │   ├── Layout.vue    # 主布局
│   │   ├── agent/        # Agent管理
│   │   │   ├── Index.vue # Agent列表
│   │   │   └── Detail.vue # Agent详情
│   │   ├── alert/        # 告警管理
│   │   │   └── Index.vue
│   │   └── baseline/     # 基线管理
│   │       └── Index.vue
│   ├── App.vue           # 根组件
│   └── main.js           # 入口文件
├── index.html            # HTML模板
├── package.json          # 项目配置
└── vite.config.js        # Vite配置
```

---

## 🎨 技术栈

- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite 5
- **UI组件**: Element Plus
- **路由**: Vue Router 4
- **状态管理**: Pinia 2
- **HTTP客户端**: Axios
- **图表**: ECharts 5
- **图标**: @element-plus/icons-vue

---

## 🔧 配置说明

### API代理配置

开发环境默认代理到 `http://localhost:8080`，可在 `vite.config.js` 中修改：

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8080',  // 后端地址
      changeOrigin: true
    }
  }
}
```

### 环境变量

可以创建 `.env` 文件配置环境变量：

```bash
VITE_API_BASE_URL=http://localhost:8080
```

---

## 📝 使用说明

### 1. 登录系统

- 默认账号: `admin`
- 默认密码: `admin123`
- 登录后会保存认证信息到 localStorage

### 2. 查看Agent列表

- 访问"Agent管理"菜单
- 可以搜索、筛选Agent
- 点击"详情"查看Agent详细信息

### 3. 查看Agent详情

- 点击Agent列表中的"详情"按钮
- 可以查看：
  - 进程信息（PID、名称、CPU、内存、状态）
  - 开放端口（端口、协议、状态、进程）
  - 安装软件（名称、版本、厂商、安装日期）
  - 网络连接（本地/远程地址、状态、进程）
  - 网络拓扑图（可视化展示）
  - 流量统计（入站/出站流量趋势）

### 4. 管理基线规则

- 访问"基线管理"菜单
- 可以新增、编辑、删除基线规则
- 查看基线检查结果

### 5. 处理告警

- 访问"告警管理"菜单
- 查看告警统计信息
- 可以按等级、状态、时间筛选
- 单条处理或批量处理告警

---

## 🎯 开发说明

### 添加新页面

1. 在 `src/views/` 下创建页面组件
2. 在 `src/router/index.js` 中添加路由配置
3. 如果需要菜单，在 Layout.vue 的 `menuRoutes` 中添加

### 添加新API接口

1. 在 `src/api/` 下创建对应的API文件
2. 使用 `request` 封装发送请求
3. 在页面中导入使用

### 状态管理

使用 Pinia 管理全局状态，示例：

```javascript
import { defineStore } from 'pinia'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
userStore.token
userStore.username
```

---

## 🐛 已知问题

1. 后端API使用模拟数据，部分功能为展示效果
2. 登录功能使用模拟认证，需要对接真实后端
3. 部分接口可能返回格式不一致，需要根据实际后端调整

---

## 📞 技术支持

如有问题，请查看：
- [Vue 3 文档](https://cn.vuejs.org/)
- [Element Plus 文档](https://element-plus.org/)
- [Vite 文档](https://cn.vitejs.dev/)
