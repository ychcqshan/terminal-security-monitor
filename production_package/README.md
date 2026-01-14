# 生产环境快速部署指南

## 问题说明

由于沙箱环境的网络限制，外部Agent无法直接连接到沙箱的后端服务。**推荐在生产环境直接启动Mock后端服务**。

---

## 📦 生产部署包内容

```
production_package/
├── mock_backend.py              # Mock后端服务
├── start_backend.sh              # Linux/macOS启动脚本
├── start_backend.bat             # Windows启动脚本
├── agent_config_local.json       # Agent本地配置
└── README.md                     # 本文档
```

---

## 🚀 快速部署步骤

### 第一步：上传文件到生产环境

将以下文件上传到生产终端的某个目录（如 `/opt/terminal-monitor/`）：
- `mock_backend.py`
- `start_backend.sh` (Linux/macOS) 或 `start_backend.bat` (Windows)

**Linux/macOS**:
```bash
scp -r production_package/* user@production-server:/opt/terminal-monitor/
```

**Windows**:
手动复制文件到目标目录

---

### 第二步：启动Mock后端服务

#### Linux/macOS

```bash
# 1. 进入目录
cd /opt/terminal-monitor

# 2. 添加执行权限
chmod +x start_backend.sh

# 3. 启动后端服务（前台运行）
./start_backend.sh

# 4. 后台运行（推荐）
nohup python3 mock_backend.py > backend.log 2>&1 &
echo $! > backend.pid
```

#### Windows

```cmd
# 1. 进入目录
cd C:\path\to\terminal-monitor

# 2. 双击运行 start_backend.bat

# 或在命令行中运行
python mock_backend.py
```

---

### 第三步：验证后端服务

**测试服务是否正常运行**:

```bash
# Linux/macOS/Windows (在PowerShell或WSL中)
curl http://localhost:8080/api/health
```

**预期输出**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "UP",
    "timestamp": "2026-01-13T21:30:00.530050",
    "service": "terminal-security-monitor-mock",
    "agents_count": 0
  }
}
```

---

### 第四步：配置并启动Agent

#### 1. 创建Agent配置文件

在Agent程序所在目录创建 `config/agent_config_local.json`:

```json
{
  "agent_id": "local-agent-001",
  "server_url": "http://localhost:8080",
  "collect_interval": 30,
  "report_interval": 60,
  "heartbeat_interval": 30,
  "enable_network_monitor": false,
  "enable_security_check": true,
  "enable_data_storage": true,
  "storage_path": "agent_data.db",
  "log_level": "INFO",
  "max_retries": 5,
  "retry_delay": 10
}
```

**重要配置项**:
- `agent_id`: 改为唯一的Agent标识
- `server_url`: 必须是 `http://localhost:8080`

#### 2. 启动Agent

**Linux/macOS**:
```bash
cd /opt/terminal-security-monitor/agent

# 前台运行
python3 agent.py --config config/agent_config_local.json

# 后台运行
nohup python3 agent.py --config config/agent_config_local.json > agent.log 2>&1 &
```

**Windows**:
```cmd
cd C:\path\to\terminal-security-monitor\agent
python agent.py --config config\agent_config_local.json
```

---

### 第五步：验证Agent连接

#### 1. 查看Agent日志

```bash
tail -f agent.log
```

**成功的日志示例**:
```
2026-01-13 21:35:00,123 - INFO - Agent启动成功
2026-01-13 21:35:00,125 - INFO - 正在连接服务器: http://localhost:8080
2026-01-13 21:35:00,456 - INFO - Agent注册成功: local-agent-001
2026-01-13 21:35:00,789 - INFO - 上报进程数据成功
2026-01-13 21:35:01,234 - INFO - 上报端口数据成功
```

#### 2. 查看后端接收的数据

```bash
# 查看后端日志
tail -f backend.log

# 或查询API
curl http://localhost:8080/api/terminals
```

---

## 📊 验证完整流程

```bash
# 1. 检查后端服务状态
curl http://localhost:8080/api/health

# 2. 查看已注册的Agent
curl http://localhost:8080/api/terminals

# 3. 查看Agent日志
tail -20 agent.log

# 4. 查看后端日志
tail -20 backend.log
```

---

## 🛑 停止服务

### 停止后端服务

**Linux/macOS**:
```bash
# 如果使用PID文件
kill $(cat backend.pid)

# 或查找进程
ps aux | grep mock_backend
kill <PID>

# 或使用端口查找
lsof -t -i:8080 | xargs kill
```

**Windows**:
```cmd
# 查找进程
tasklist | findstr python
taskkill /PID <PID> /F
```

### 停止Agent

```bash
# Linux/macOS
ps aux | grep agent.py
kill <PID>

# Windows
tasklist | findstr python
taskkill /PID <PID> /F
```

---

## 🔧 故障排查

### 问题1: 后端启动失败

**错误**: `Address already in use`

**解决**:
```bash
# 查找占用8080端口的进程
lsof -i :8080

# 停止该进程
kill -9 <PID>
```

---

### 问题2: Agent连接超时

**错误**: `Connection to localhost timed out`

**解决**:
1. 确认后端服务正在运行: `curl http://localhost:8080/api/health`
2. 检查Agent配置中的 `server_url` 是否为 `http://localhost:8080`
3. 检查防火墙是否阻止了localhost连接

---

### 问题3: Agent注册失败 (404)

**错误**: `404 Not Found`

**解决**:
1. 确认后端服务版本与Agent匹配
2. 检查后端日志中的请求路径
3. 使用 `/api/agents/register` 接口注册

---

## 📋 前置要求

### Python环境
- Python 3.8 或更高版本

### 端口要求
- 8080端口必须可用（Mock后端服务）

### 依赖包
Mock后端不需要额外依赖，仅使用Python标准库。

---

## 🎯 架构说明

### 当前部署架构
```
┌─────────────────┐
│   生产终端      │
│                 │
│  ┌───────────┐  │
│  │   Agent   │  │
│  └─────┬─────┘  │
│        │        │
│        ▼        │
│  ┌───────────┐  │
│  │Mock Backend│  │
│  └───────────┘  │
│   Port 8080     │
└─────────────────┘
```

### 原计划架构（网络隔离导致不可用）
```
┌─────────────┐         ┌─────────────┐
│  生产终端    │         │   沙箱环境   │
│             │         │             │
│  ┌───────┐  │  X ✗    │  ┌───────┐  │
│  │ Agent │──┼────────→│  │Backend│  │
│  └───────┘  │  网络不通 │  └───────┘  │
└─────────────┘         └─────────────┘
     115.190.93.94         9.128.162.235
      (8080端口被阻止)
```

---

## 📞 技术支持

如遇问题，请提供：
1. 后端日志 (`backend.log`)
2. Agent日志 (`agent.log`)
3. 错误截图
4. 操作系统和Python版本信息

---

## ✅ 部署检查清单

部署前请确认：
- [ ] Python 3.8+ 已安装
- [ ] 8080端口未被占用
- [ ] 已上传所有必要文件
- [ ] 已修改Agent的 `agent_id` 为唯一值
- [ ] 后端服务可以正常访问: `curl http://localhost:8080/api/health`

部署后请验证：
- [ ] 后端服务日志无错误
- [ ] Agent日志显示注册成功
- [ ] 可以通过API查询到Agent: `curl http://localhost:8080/api/terminals`
- [ ] 后端日志显示收到数据上报

---

## 🎉 完成！

按照以上步骤操作，您应该可以在生产环境成功部署Agent和Mock后端服务。

**现在可以开始监控了！**
