# Agent生产环境部署指南

## ⚠️ 重要：网络连接问题

### 当前网络状况
- **沙箱内网IP**: 9.128.162.235:8080（仅沙箱内可访问）
- **沙箱公网IP**: 115.190.93.94:8080（防火墙阻止外部访问）
- **结果**: 外部Agent无法连接到沙箱后端服务

### 推荐解决方案

**在生产环境本地启动Mock后端服务**

详细指南请查看: [生产环境快速部署](../production_package/README.md)

快速部署包位置: `terminal-security-monitor/production_package/`

```bash
# 一键部署
cd production_package
./deploy.sh
```

### 如果仍需连接沙箱（不推荐）

如果您的生产终端与沙箱在**同一网络**，可能可以访问内网IP。请先测试：

```bash
# 测试连接
curl http://9.128.162.235:8080/api/health

# 如果成功，可以使用原配置
# 如果超时，请使用本地部署方案
```

---

## 后端服务状态

✅ **Mock后端服务已启动（沙箱环境）**

- **服务地址**: `http://9.128.162.235:8080`
- **服务状态**: 运行中
- **健康检查**: 正常响应
- **限制**: 仅沙箱内网可访问，外部无法连接

- **支持API**:
  - `GET /api/health` - 健康检查
  - `GET /api/terminals` - 获取终端列表
  - `POST /api/agents/register` - Agent注册
  - `POST /api/agents/{agent_id}/heartbeat` - 心跳上报
  - `POST /api/agents/{agent_id}/data` - 数据上报

---

## Agent配置信息

### 1. 服务器连接信息

```json
{
  "server_url": "http://9.128.162.235:8080"
}
```

**注意**:
- 使用 `http://` 协议（非https）
- 端口为 `8080`
- IP地址: `9.128.162.235`

### 2. 完整配置文件示例

在Agent程序所在目录的 `config/agent_config_production.json` 中配置：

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

### 3. 配置项说明

| 配置项 | 说明 | 推荐值 |
|--------|------|--------|
| `agent_id` | Agent唯一标识符 | 生产环境建议使用机器名或UUID |
| `server_url` | 后端服务地址 | `http://9.128.162.235:8080` |
| `collect_interval` | 数据采集间隔（秒） | 30 |
| `report_interval` | 数据上报间隔（秒） | 60 |
| `heartbeat_interval` | 心跳上报间隔（秒） | 30 |
| `enable_network_monitor` | 是否启用网络监控 | false（需要root权限） |
| `enable_security_check` | 是否启用安全检查 | true |
| `enable_data_storage` | 是否本地存储数据 | true |
| `storage_path` | 本地数据库路径 | `agent_data.db` |
| `log_level` | 日志级别 | INFO |
| `max_retries` | 最大重试次数 | 5 |
| `retry_delay` | 重试延迟（秒） | 10 |

---

## Agent部署步骤

### 前置要求

1. **Python环境**: Python 3.8 或更高版本
2. **系统权限**: 
   - 基础监控: 普通用户权限
   - 网络监控: 需要 root/administrator 权限
3. **网络连通性**: 需要能够访问 `9.128.162.235:8080`

### 安装步骤

1. **上传Agent程序**到目标终端
   ```bash
   # 方式1: 使用Python源码运行
   scp -r terminal-security-monitor/agent user@target:/opt/

   # 方式2: 使用已编译的可执行文件（如已打包）
   scp terminal-monitor.exe user@target:/opt/
   ```

2. **配置Agent**
   ```bash
   # 进入配置目录
   cd /opt/terminal-security-monitor/agent/config

   # 编辑配置文件
   vim agent_config_production.json

   # 修改 agent_id 为唯一标识
   # 例如：使用机器名
   # "agent_id": "your-hostname-001"
   ```

3. **安装依赖**（如使用Python源码）
   ```bash
   cd /opt/terminal-security-monitor/agent
   pip install -r requirements.txt
   ```

4. **启动Agent**

   **Linux/macOS**:
   ```bash
   # 使用Python运行
   python3 main.py --config config/agent_config_production.json

   # 后台运行
   nohup python3 main.py --config config/agent_config_production.json > agent.log 2>&1 &

   # 查看日志
   tail -f agent.log
   ```

   **Windows**:
   ```cmd
   # 使用Python运行
   python main.py --config config\agent_config_production.json

   # 使用可执行文件
   terminal-monitor.exe --config config\agent_config_production.json
   ```

---

## 验证Agent连接

### 1. 检查Agent日志

成功连接的日志示例：
```
2026-01-13 20:45:00,123 - INFO - Agent启动成功
2026-01-13 20:45:00,125 - INFO - 正在连接服务器: http://9.128.162.235:8080
2026-01-13 20:45:00,456 - INFO - Agent注册成功: production-agent-001
2026-01-13 20:45:00,457 - INFO - 开始数据采集...
2026-01-13 20:45:00,789 - INFO - 上报进程数据成功
2026-01-13 20:45:01,234 - INFO - 上报端口数据成功
2026-01-13 20:45:01,567 - INFO - 上报安装包数据成功
2026-01-13 20:45:02,012 - INFO - 上报基线检查结果成功
```

### 2. 在后端查看Agent状态

```bash
# 查看健康状态
curl http://9.128.162.235:8080/api/health

# 查看已注册的Agent列表
curl http://9.128.162.235:8080/api/terminals
```

### 3. 查看后端日志

```bash
# 在沙箱环境中查看
tail -f /tmp/mock_backend.log
```

---

## 故障排查

### 问题1: 连接超时
**可能原因**:
- 网络不通，无法访问 9.128.162.235:8080
- 防火墙阻止了出站连接

**解决方法**:
```bash
# 测试网络连通性
ping 9.128.162.235
telnet 9.128.162.235 8080
curl http://9.128.162.235:8080/api/health
```

### 问题2: SSL错误
**错误信息**: `SSL: WRONG_VERSION_NUMBER`

**解决方法**:
- 确保使用 `http://` 而非 `https://`
- 检查配置文件中的 `server_url` 是否正确

### 问题3: Agent注册失败 (404)
**可能原因**:
- API路径错误
- 后端服务未启动

**解决方法**:
- 确认后端服务状态：`curl http://9.128.162.235:8080/api/health`
- 检查Agent代码中的API路径是否正确

### 问题4: 权限不足
**错误信息**: `Permission denied`

**解决方法**:
- 基础监控功能不需要root权限
- 如需启用网络监控 (`enable_network_monitor: true`)，需要使用sudo或管理员权限运行

---

## 网络监控说明

默认配置中 `enable_network_monitor` 为 `false`，因为网络监控需要管理员权限。

**如需启用网络监控**：

1. 修改配置文件：
```json
{
  "enable_network_monitor": true
}
```

2. 使用管理员权限启动：
   ```bash
   # Linux/macOS
   sudo python3 main.py --config config/agent_config_production.json

   # Windows
   右键以管理员身份运行终端
   ```

**注意**:
- 网络监控会捕获网络流量，可能影响系统性能
- 建议在生产环境中谨慎使用

---

## 安全建议

1. **生产环境使用真实HTTPS**:
   - 当前Mock后端仅支持HTTP
   - 生产环境应配置SSL证书，使用HTTPS

2. **配置认证机制**:
   - 添加API Key认证
   - 实现Agent身份验证

3. **数据加密**:
   - 敏感数据上报前进行加密

4. **防火墙策略**:
   - 仅允许必要的端口访问
   - 配置白名单限制Agent连接

---

## 联系与支持

如遇到问题，请提供：
- Agent日志文件 (`agent.log`)
- 错误截图
- 配置文件内容（去除敏感信息）
