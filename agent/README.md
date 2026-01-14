# 终端安全监控Agent

终端Agent是终端一体化安全监控系统的一部分，负责采集终端主机信息、进行安全基线检查，并将数据上报到后台服务器。

## 功能特性

- **系统信息采集**
  - 进程信息采集（进程名、PID、CPU、内存等）
  - 开放端口服务采集（端口号、进程、状态等）
  - 安装程序采集（软件包列表）
- **网络流量监控**
  - 实时网络拓扑构建
  - 流量统计
  - 网络异常检测
- **安全基线检查**
  - 进程安全检查
  - 端口安全检查
  - 系统配置检查
  - 网络配置检查
- **数据存储**
  - SQLite本地存储
- **数据上报**
  - HTTP上报到后台服务器

## 安装部署

### 1. 环境要求

- Python 3.8+
- root权限（用于完整采集系统信息）

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置

编辑 `config/agent_config.json`：

```json
{
  "agent_id": "agent-001",
  "server_url": "http://localhost:8080",
  "collect_interval": 60,
  "report_interval": 300,
  "heartbeat_interval": 60,
  "enable_network_monitor": true,
  "enable_security_check": true,
  "enable_data_storage": true,
  "storage_path": "agent_data.db",
  "log_level": "INFO",
  "max_retries": 3,
  "retry_delay": 5
}
```

### 4. 运行

```bash
sudo python agent.py
```

或指定配置文件：

```bash
sudo python agent.py -c /path/to/config.json
```

## 配置说明

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| agent_id | Agent唯一标识 | 自动生成 |
| server_url | 后台服务器地址 | http://localhost:8080 |
| collect_interval | 数据采集间隔（秒） | 60 |
| report_interval | 数据上报间隔（秒） | 300 |
| heartbeat_interval | 心跳间隔（秒） | 60 |
| enable_network_monitor | 是否启用网络监控 | true |
| enable_security_check | 是否启用安全检查 | true |
| enable_data_storage | 是否启用本地存储 | true |
| storage_path | 数据库文件路径 | agent_data.db |
| log_level | 日志级别 | INFO |
| max_retries | 上报失败重试次数 | 3 |
| retry_delay | 重试延迟（秒） | 5 |

## 使用示例

### 仅注册Agent

```bash
python agent.py --register-only
```

### 查看日志

```bash
tail -f agent.log
```

### 停止Agent

```bash
# 按 Ctrl+C 或发送 SIGTERM 信号
kill -TERM <pid>
```

## 安全基线规则

系统内置了以下安全基线检查规则：

### 进程检查
- 可疑进程检测
- 高权限进程检测

### 端口检查
- 可疑端口检测
- 绑定所有接口检测

### 系统检查
- SSH配置检查
- 防火墙状态检查
- 系统更新检查
- 密码策略检查

### 网络检查
- DNS配置检查
- 网络接口检查

## 常见问题

### 1. 权限不足

某些系统信息需要root权限才能采集，建议以root用户运行：

```bash
sudo python agent.py
```

### 2. 无法连接服务器

检查：
- 后台服务器是否启动
- 网络连接是否正常
- server_url配置是否正确
- 防火墙是否阻止连接

### 3. 数据上报失败

检查：
- 服务器API是否正常
- 网络是否通畅
- 日志中的错误信息

## 数据结构

### 采集的数据格式

```json
{
  "collect_time": "2024-01-01T00:00:00",
  "processes": [
    {
      "pid": 1,
      "name": "systemd",
      "username": "root",
      "cpu_percent": 0.1,
      "memory_percent": 0.5,
      ...
    }
  ],
  "ports": [
    {
      "local_address": "0.0.0.0",
      "local_port": 22,
      "protocol": "tcp",
      "status": "LISTEN",
      ...
    }
  ],
  "packages": [
    {
      "name": "openssh-server",
      "version": "8.9p1",
      "manager": "dpkg",
      ...
    }
  ],
  "network_topology": {
    "nodes": [...],
    "links": [...],
    "network_stats": {...}
  }
}
```

## 开发

### 添加新的采集器

1. 在 `collectors/` 目录下创建新的采集器类
2. 实现 `collect()` 方法
3. 在 `collectors/__init__.py` 中导出
4. 在 `agent.py` 中调用

### 添加新的安全基线规则

1. 在 `security/baseline_checker.py` 中添加检查方法
2. 在 `check_all()` 方法中调用
3. 在 `_load_default_rules()` 中定义规则

## 许可证

MIT License
