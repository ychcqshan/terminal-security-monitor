# 终端安全监控前端

基于Vue 3 + Element Plus的前端管理界面，提供终端监控、网络拓扑可视化、安全基线管理和告警管理功能。

## 技术栈

- Vue 3
- Vue Router
- Element Plus
- ECharts
- Axios
- Vite

## 功能模块

- **监控面板**: 实时展示终端状态和告警信息
- **终端管理**: 查看终端列表和详细信息
- **网络拓扑**: 可视化展示网络连接关系
- **安全基线**: 查看安全基线检查结果
- **告警管理**: 告警列表和处理

## 安装部署

### 1. 安装依赖

```bash
npm install
```

### 2. 开发模式运行

```bash
npm run dev
```

访问: http://localhost:3000

### 3. 生产构建

```bash
npm run build
```

构建产物在 `dist` 目录中。

### 4. 部署

将 `dist` 目录中的文件部署到Web服务器（Nginx、Apache等）。

## 配置说明

### API代理配置

在 `vite.config.js` 中配置API代理：

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8080',
      changeOrigin: true
    }
  }
}
```

### 后台服务地址

生产环境需要修改 `src/api/index.js` 中的 `baseURL`：

```javascript
const request = axios.create({
  baseURL: 'http://your-backend-server:8080/api',
  timeout: 10000
})
```

## 项目结构

```
src/
├── api/              # API接口
├── router/           # 路由配置
├── views/            # 页面组件
│   ├── Dashboard.vue     # 监控面板
│   ├── Terminals.vue      # 终端列表
│   ├── TerminalDetail.vue # 终端详情
│   ├── Network.vue        # 网络拓扑
│   ├── Security.vue       # 安全基线
│   └── Alerts.vue         # 告警管理
├── App.vue           # 根组件
└── main.js           # 入口文件
```

## 开发说明

### 添加新页面

1. 在 `src/views/` 下创建页面组件
2. 在 `src/router/index.js` 中添加路由
3. 在 `App.vue` 中的菜单中添加入口

### 添加API接口

在 `src/api/index.js` 中添加新的API方法：

```javascript
export const api = {
  newApi: (params) => request.get('/new-endpoint', { params })
}
```

### 使用组件

参考 Element Plus 官方文档: https://element-plus.org/

## 浏览器兼容性

支持现代浏览器：
- Chrome >= 87
- Firefox >= 78
- Safari >= 14
- Edge >= 88

## 许可证

MIT License
