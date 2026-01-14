# 终端安全监控系统 - 完整文档

## 📋 项目概述

终端安全监控系统是一个完整的安全监控解决方案，由三部分组成：

1. **终端Agent**: 负责采集终端信息（进程、端口、软件、网络流量等）
2. **后端服务**: 接收Agent数据、存储、分析、提供API接口
3. **Web管理界面**: 提供可视化的管理界面

---

## 🚀 快速开始

### 方式1: Docker 部署（推荐生产环境）

Docker 部署是最简单、最可靠的方式，特别适合生产环境。

```bash
# 1. 进入项目目录
cd terminal-security-monitor

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，修改必要的配置

# 3. 启动所有服务
docker-compose up -d

# 或使用 Makefile
make deploy

# 4. 查看服务状态
docker-compose ps

# 5. 访问系统
# 前端: http://localhost
# 后端: http://localhost:8080/api
```

详细文档请查看 [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)

### 方式2: 传统方式启动

#### 1. 启动后端服务

```bash
# 方式1: 使用生产部署包（推荐）
cd terminal-security-monitor/production_package
./deploy.sh

# 方式2: 手动启动
cd terminal-security-monitor/test
python3 mock_backend.py
```

后端服务将在 `http://localhost:8080` 启动

#### 2. 启动Web前端

```bash
cd terminal-security-monitor/web

# 方式1: 使用启动脚本
./start.sh

# 方式2: 手动启动
npm run dev
```

Web界面将在 `http://localhost:3000` 启动

#### 3. 访问系统

1. 打开浏览器访问: http://localhost:3000
2. 使用默认账号登录:
   - 用户名: `admin`
   - 密码: `admin123`

---

## 📦 项目结构

```
terminal-security-monitor/
├── agent/                   # Agent程序
│   ├── agent.py            # Agent主程序
│   ├── collectors/         # 数据采集器
│   ├── network_monitor/    # 网络监控
│   ├── storage/            # 数据存储
│   ├── reporter/           # 数据上报
│   ├── security/           # 安全基线检查
│   └── config/             # 配置文件
│
├── backend/                # 后端服务（Java Spring Boot）
│   ├── src/               # Java源代码
│   ├── pom.xml            # Maven配置
│   ├── Dockerfile         # Docker镜像构建文件
│   └── README.md          # 后端文档
│
├── frontend/              # 前端界面（Vue.js）
│   ├── src/              # Vue源代码
│   ├── package.json      # NPM配置
│   ├── Dockerfile        # Docker镜像构建文件
│   ├── nginx.conf        # Nginx配置
│   └── README.md         # 前端文档
│
├── docker/               # Docker相关配置
│   └── mysql/            # MySQL初始化脚本
│
├── test/                 # 测试环境
│   └── mock_backend.py  # Mock后端服务
│
├── production_package/   # 生产部署包
│   ├── mock_backend.py  # Mock后端服务
│   ├── deploy.sh       # 一键部署脚本
│   └── README.md       # 部署指南
│
├── web/                 # Web管理界面（旧版）
│   ├── src/
│   ├── api/            # API接口
│   ├── views/          # 页面组件
│   ├── router/         # 路由配置
│   ├── store/          # 状态管理
│   └── utils/          # 工具函数
│
└── docs/                # 文档
    ├── README.md       # 项目总览
    ├── DEPLOYMENT_GUIDE.md  # 部署指南
    ├── DOCKER_DEPLOYMENT.md # Docker部署指南
    └── SOLUTION_SUMMARY.md # 解决方案
```

---

## 🎯 功能模块

### 1. Agent功能

#### 数据采集
- ✅ 进程信息采集（PID、名称、CPU、内存、状态）
- ✅ 开放端口采集（端口、协议、状态、进程关联）
- ✅ 安装软件采集（名称、版本、厂商、安装日期）
- ✅ 网络连接采集（本地/远程地址、状态、协议）
- ✅ 网络流量统计（入站/出站流量）

#### 安全基线检查
- ✅ 端口安全检查
- ✅ 进程安全检查
- ✅ 软件版本检查
- ✅ 配置文件检查
- ✅ 服务状态检查

#### 数据上报
- ✅ HTTP数据上报
- ✅ 心跳机制
- ✅ 重试机制
- ✅ 本地存储（SQLite）

### 2. 后端服务功能

#### API接口
- ✅ 健康检查: `GET /api/health`
- ✅ Agent注册: `POST /api/agents/register`
- ✅ Agent心跳: `POST /api/agents/{id}/heartbeat`
- ✅ 数据上报: `POST /api/agents/{id}/data`
- ✅ Agent列表: `GET /api/terminals`
- ✅ 告警管理接口
- ✅ 基线管理接口

#### 数据存储
- ✅ Agent信息存储
- ✅ 进程数据存储
- ✅ 端口数据存储
- ✅ 软件数据存储
- ✅ 网络数据存储
- ✅ 告警数据存储
- ✅ 基线数据存储

### 3. Web管理界面功能

#### 用户认证
- ✅ 登录界面
- ✅ 表单验证
- ✅ 用户信息展示

#### Agent管理
- ✅ Agent列表展示
- ✅ Agent详情查看
- ✅ 进程信息列表
- ✅ 端口信息列表
- ✅ 软件信息列表
- ✅ 网络连接列表
- ✅ 网络拓扑图（ECharts）
- ✅ 流量统计图

#### 基线管理
- ✅ 基线列表
- ✅ 新增基线规则
- ✅ 编辑基线规则
- ✅ 删除基线规则
- ✅ 基线检查结果展示

#### 告警管理
- ✅ 告警列表
- ✅ 告警统计
- ✅ 告警等级筛选
- ✅ 告警状态筛选
- ✅ 告警详情查看
- ✅ 单条处理告警
- ✅ 批量处理告警

#### Dashboard
- ✅ 统计卡片
- ✅ Agent在线状态图
- ✅ 告警分布图
- ✅ 最近告警列表

---

## 🔧 技术栈

### Docker 部署（推荐）
- **容器编排**: Docker Compose
- **数据库**: MySQL 8.0
- **Web服务器**: Nginx
- **后端**: Java 17 + Spring Boot 3.2
- **前端**: Node.js 18 + Vue 3

### Agent
- **语言**: Python 3.8+
- **依赖**:
  - psutil (系统信息采集)
  - scapy (网络抓包)
  - requests (HTTP请求)
  - sqlite3 (本地存储)

### 后端
- **语言**: Python 3.8+
- **框架**: http.server (标准库)
- **存储**: 内存存储（可扩展为数据库）

### Web前端
- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite 5
- **UI组件**: Element Plus
- **路由**: Vue Router 4
- **状态管理**: Pinia 2
- **图表**: ECharts 5
- **HTTP客户端**: Axios

---

## 🛠️ Docker 常用命令

### 使用 Makefile（推荐）

```bash
make help          # 查看所有可用命令
make deploy        # 快速部署
make build         # 构建所有镜像
make up            # 启动所有服务
make down          # 停止所有服务
make restart       # 重启所有服务
make logs          # 查看所有日志
make status        # 检查服务健康状态
make backup        # 备份数据库
make restore       # 恢复数据库
make clean         # 清理所有资源
```

### 使用 Docker Compose

```bash
# 启动服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose stop

# 重启服务
docker-compose restart

# 删除服务
docker-compose down -v
```

详细文档请查看 [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)

---

## 📝 使用说明

### Agent部署

#### 1. 配置Agent

编辑 `agent/config/agent_config_local.json`:

```json
{
  "agent_id": "your-agent-id",
  "server_url": "http://localhost:8080",
  "collect_interval": 30,
  "report_interval": 60,
  "heartbeat_interval": 30
}
```

#### 2. 启动Agent

```bash
cd terminal-security-monitor/agent

# 前台运行
python3 agent.py --config config/agent_config_local.json

# 后台运行
nohup python3 agent.py --config config/agent_config_local.json > agent.log 2>&1 &
```

### Web界面使用

#### 1. 登录
- 访问: http://localhost:3000
- 账号: `admin`
- 密码: `admin123`

#### 2. 查看Agent
- 点击"Agent管理"菜单
- 可以看到所有已注册的Agent
- 点击"详情"查看Agent详细信息

#### 3. 查看进程/端口/软件/网络
- 在Agent详情页面切换标签
- 可以查看进程列表、端口列表、软件列表、网络连接
- 网络页面包含网络拓扑图

#### 4. 管理基线
- 点击"基线管理"菜单
- 可以新增、编辑、删除基线规则
- 查看基线检查结果

#### 5. 处理告警
- 点击"告警管理"菜单
- 查看告警列表和统计
- 可以单条或批量处理告警

---

## 🎨 界面截图

### 登录页面
- 简洁的登录界面
- 表单验证
- 默认账号提示

### Dashboard
- 数据统计卡片
- 图表展示
- 最近告警列表

### Agent列表
- 表格展示Agent
- 搜索和筛选
- 操作按钮

### Agent详情
- 基本信息
- 进程信息表格
- 端口信息表格
- 软件信息表格
- 网络连接表格
- 网络拓扑图
- 流量统计图

### 基线管理
- 基线列表
- 新增/编辑对话框
- 搜索和筛选

### 告警管理
- 告警列表
- 告警统计
- 处理对话框
- 批量处理

---

## 🔍 故障排查

### Agent无法连接

**问题**: Agent连接超时

**解决**:
1. 确认后端服务已启动: `curl http://localhost:8080/api/health`
2. 检查配置文件中的 `server_url`
3. 确保网络连通性

### Web前端无法访问

**问题**: 前端启动失败

**解决**:
1. 确认Node.js版本 >= 16
2. 删除 `node_modules` 重新安装: `rm -rf node_modules && npm install`
3. 检查端口3000是否被占用

### 数据不显示

**问题**: Agent已注册但数据不显示

**解决**:
1. 检查Agent日志: `tail -f agent.log`
2. 检查后端日志: `tail -f backend.log`
3. 确认Agent数据上报间隔

---

## 📊 API文档

### Agent注册

```http
POST /api/agents/register
Content-Type: application/json

{
  "agent_id": "agent-001",
  "hostname": "server-01",
  "ip_address": "192.168.1.101",
  "os_version": "Linux Ubuntu 20.04",
  "agent_version": "1.0.0"
}
```

### 健康检查

```http
GET /api/health

Response:
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "UP",
    "timestamp": "2026-01-13T21:30:00.530050",
    "service": "terminal-security-monitor-mock",
    "agents_count": 1
  }
}
```

### 获取Agent列表

```http
GET /api/terminals

Response:
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "agent_id": "agent-001",
      "hostname": "server-01",
      "status": "ONLINE",
      "last_seen": "2026-01-13T21:30:00"
    }
  ]
}
```

---

## 🚧 未来计划

- [ ] 实现真实的Spring Boot后端
- [ ] 支持MySQL数据库存储
- [ ] 实现告警规则配置
- [ ] 支持告警通知（邮件、短信、webhook）
- [ ] 实现Agent远程控制
- [ ] 支持Agent批量部署
- [ ] 实现数据导出功能
- [ ] 支持自定义仪表板
- [ ] 实现权限管理
- [ ] 支持多租户

---

## 📄 许可证

MIT License

---

## 📞 联系方式

如有问题或建议，请联系项目维护者。
