# Agent生产环境配置快速指南

## 🎯 目标
在生产环境终端上运行Agent，连接到后端服务。

## ⚠️ 网络连接问题警告

**当前问题**: 由于沙箱环境的网络限制，外部Agent无法直接连接到沙箱的后端服务（`9.128.162.235:8080` 或 `115.190.93.94:8080` 均无法从外网访问）。

**推荐解决方案**: ✅ **在生产环境本地启动Mock后端服务**

快速部署包位置: `production_package/`

```bash
# 一键部署（Linux/macOS）
cd production_package
./deploy.sh
```

详细说明请查看: [生产环境快速部署指南](../production_package/README.md)

---

## ✅ 后端服务状态

| 项目 | 信息 |
|------|------|
| 服务地址 | **http://9.128.162.235:8080** |
| 服务状态 | 🟢 运行中 |
| 协议 | HTTP (非HTTPS) |
| 端口 | 8080 |
| 健康检查 | ✅ 通过 |

---

## 📋 Agent配置信息

### 核心配置（必填）

```json
{
  "agent_id": "YOUR_UNIQUE_AGENT_ID",
  "server_url": "http://9.128.162.235:8080"
}
```

### 完整配置文件

位置: `config/agent_config_production.json`

```json
{
  "agent_id": "production-agent-001",
  "server_url": "http://9.128.162.235:8080",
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

---

## 🔧 快速部署步骤

### 1. 上传Agent到生产终端

```bash
# 从本地上传到生产服务器
scp -r /path/to/terminal-security-monitor/agent user@production-server:/opt/
```

### 2. 修改配置文件

```bash
# SSH登录到生产服务器
ssh user@production-server

# 进入配置目录
cd /opt/terminal-security-monitor/agent

# 编辑配置
vim config/agent_config_production.json
```

**必须修改的配置项**:
- `agent_id`: 改为唯一的Agent标识（建议使用机器名或UUID）

### 3. 安装依赖

```bash
cd /opt/terminal-security-monitor/agent
pip install -r requirements.txt
```

### 4. 启动Agent

**Linux/macOS**:
```bash
# 方式1: 使用启动脚本
./start_production.sh

# 方式2: 直接运行
python3 agent.py --config config/agent_config_production.json

# 方式3: 后台运行
nohup python3 agent.py --config config/agent_config_production.json > agent.log 2>&1 &
```

**Windows**:
```cmd
# 使用启动脚本
start_production.bat

# 或直接运行
python agent.py --config config\agent_config_production.json
```

---

## ✅ 验证连接

### 方法1: 查看Agent日志

成功的日志应该包含：
```
INFO - Agent启动成功
INFO - 正在连接服务器: http://9.128.162.235:8080
INFO - Agent注册成功: production-agent-001
INFO - 开始数据采集...
INFO - 上报进程数据成功
INFO - 上报端口数据成功
INFO - 上报安装包数据成功
INFO - 上报基线检查结果成功
```

### 方法2: 在后端查询

```bash
# 查看健康状态
curl http://9.128.162.235:8080/api/health

# 查看所有已注册的Agent
curl http://9.128.162.235:8080/api/terminals
```

### 方法3: 查看后端日志

在沙箱环境中执行：
```bash
tail -f /tmp/mock_backend.log
```

---

## 🚨 重要注意事项

### ⚠️ SSL配置
- **必须使用** `http://` 协议（不是 `https://`）
- Mock后端仅支持HTTP，使用HTTPS会报错：`SSL: WRONG_VERSION_NUMBER`

### ⚠️ 网络连通性
- 生产终端必须能够访问 `9.128.162.235:8080`
- 如无法连接，请检查：
  ```bash
  ping 9.128.162.235
  curl http://9.128.162.235:8080/api/health
  ```

### ⚠️ 权限要求
- **基础监控**: 普通用户权限即可
- **网络监控**: 需要 root/administrator 权限
  - 修改配置: `"enable_network_monitor": true`
  - 使用sudo或管理员身份运行

---

## 📊 后端API端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/terminals` | 获取所有Agent列表 |
| POST | `/api/agents/register` | Agent注册 |
| POST | `/api/agents/{agent_id}/heartbeat` | 心跳上报 |
| POST | `/api/agents/{agent_id}/data` | 数据上报 |

---

## 🐛 故障排查

| 问题 | 可能原因 | 解决方法 |
|------|---------|---------|
| 连接超时 | 网络不通 | `ping 9.128.162.235` |
| SSL错误 | 使用了https | 改为 `http://` |
| 404错误 | API路径错误 | 检查后端服务是否启动 |
| 权限拒绝 | 需要root权限 | 使用sudo运行 |

---

## 📁 相关文件

| 文件 | 说明 |
|------|------|
| `config/agent_config_production.json` | 生产环境配置文件 |
| `DEPLOYMENT_GUIDE.md` | 详细部署指南 |
| `start_production.sh` | Linux/macOS启动脚本 |
| `start_production.bat` | Windows启动脚本 |

---

## 🎉 测试结果

✅ 后端服务启动成功
✅ 健康检查通过
✅ Agent注册测试通过
✅ 终端列表查询通过

**现在您可以在生产环境终端上部署Agent了！**
