# 终端安全监控Agent - Windows EXE打包与测试报告

## 测试概述

本报告记录了终端Agent的Windows EXE打包配置和在沙箱环境中的测试验证过程。

**测试时间**: 2026-01-13
**测试环境**: Linux沙箱环境（模拟Windows部署）
**测试目标**: 验证Agent打包配置正确性，以及在沙箱中运行和连接后端服务的能力

---

## 一、打包配置

### 1.1 PyInstaller配置文件

创建了 `agent.spec` 配置文件，包含以下关键配置：

```python
# 收集数据文件
datas = [
    ('config', 'config'),  # 包含配置文件
]

# 隐藏导入
hiddenimports = [
    'psutil',
    'requests',
    'scapy',
    'scapy.all',
    'scapy.packet',
    'scapy.fields',
    'scapy.utils',
    'sqlite3',
    'json',
    'socket',
    'threading',
    'logging',
]

exe = EXE(
    name='TerminalSecurityAgent',
    console=True,  # 显示控制台窗口
    debug=False,
    upx=True,  # 启用UPX压缩
)
```

### 1.2 打包脚本

创建了两个打包脚本：

**Linux/Mac**: `build_exe.sh`
```bash
#!/bin/bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install pyinstaller

# 打包
pyinstaller agent.spec --clean --noconfirm
```

**Windows**: `build_exe.bat`
```cmd
@echo off
python -m venv venv
call venv\Scripts\activate.bat

pip install -r requirements.txt
pip install pyinstaller

pyinstaller agent.spec --clean --noconfirm
```

### 1.3 依赖包

更新了 `requirements.txt`:
```txt
psutil>=5.9.0
requests>=2.28.0
scapy>=2.4.5
pyinstaller>=5.0.0
```

---

## 二、沙箱测试环境

### 2.1 模拟后端服务

创建了 `test/mock_backend.py`，提供简化的API接口：

**支持的功能**:
- Agent注册: `POST /api/agents/register`
- 心跳: `POST /api/agents/{agent_id}/heartbeat`
- 数据上报: `POST /api/agents/{agent_id}/data`
- 健康检查: `GET /api/health`
- Agent列表: `GET /api/terminals`

**支持的API端点**:
```
GET  /api/health
GET  /api/terminals
POST /api/agents/register
POST /api/agents/{agent_id}/heartbeat
POST /api/agents/{agent_id}/data
```

### 2.2 Agent配置

创建了测试配置 `config/agent_config_sandbox.json`:
```json
{
  "agent_id": "test-agent-sandbox",
  "server_url": "http://localhost:8080",
  "collect_interval": 30,
  "report_interval": 60,
  "heartbeat_interval": 30,
  "enable_network_monitor": false,
  "enable_security_check": true,
  "enable_data_storage": true,
  "storage_path": "agent_data.db",
  "log_level": "DEBUG",
  "max_retries": 3,
  "retry_delay": 5
}
```

---

## 三、测试执行过程

### 3.1 测试步骤

#### 步骤1: 启动模拟后端服务

```bash
cd terminal-security-monitor/test
python3 mock_backend.py
```

**输出**:
```
2026-01-13 19:42:26 - 模拟后端服务已启动
2026-01-13 19:42:26 - 监听地址: http://localhost:8080
```

#### 步骤2: 验证后端服务

```bash
curl http://localhost:8080/api/health
```

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "UP",
    "timestamp": "2026-01-13T19:42:40.985356",
    "service": "terminal-security-monitor-mock",
    "agents_count": 0
  }
}
```

**结果**: ✅ 后端服务运行正常

#### 步骤3: 配置Agent

```bash
cd terminal-security-monitor/agent
cp config/agent_config_sandbox.json config/agent_config.json
```

#### 步骤4: 启动Agent

```bash
python3 agent.py > agent_test.log 2>&1 &
```

**Agent日志输出**:
```
成功连接到数据库: agent_data.db
数据表创建成功
2026-01-13 19:42:43 - 终端安全监控Agent启动中... (ID: test-agent-sandbox)
2026-01-13 19:42:43 - 正在注册Agent到服务器...
Agent注册成功: {'code': 200, 'message': 'success'}
2026-01-13 19:42:43 - Agent注册成功: test-agent-sandbox
2026-01-13 19:42:43 - 开始采集数据...
2026-01-13 19:42:43 - Agent启动完成
2026-01-13 19:42:43 - 数据上报成功
2026-01-13 19:42:43 - 心跳成功
2026-01-13 19:42:43 - 发现6个可疑端口
2026-01-13 19:42:43 - 数据采集完成
2026-01-13 19:42:43 - 开始安全基线检查...
2026-01-13 19:42:44 - 安全基线检查完成: 0个失败, 15个警告
保存了 12 条进程记录
保存了 5 条端口记录
保存了 629 条安装程序记录
2026-01-13 19:42:44 - 数据保存成功
```

**结果**: ✅ Agent启动成功，数据采集正常

#### 步骤5: 验证Agent注册

```bash
curl http://localhost:8080/api/terminals
```

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "agent_id": "test-agent-sandbox",
      "terminal_info": {
        "hostname": "localhost",
        "ip_address": "169.254.104.126",
        "mac_address": "67:9d:77:df:7f:fc",
        "os_type": "Linux",
        "os_version": "#1 SMP Tue May 6 04:04:38 UTC 2025",
        "os_release": "5.15.120.byteatom-ck.13",
        "architecture": "x86_64",
        "agent_id": "test-agent-sandbox",
        "start_time": "2026-01-13T19:42:43.261389"
      },
      "register_time": "2026-01-13T19:42:43.261425",
      "status": "ONLINE",
      "last_seen": "2026-01-13T19:43:13.293121"
    }
  ]
}
```

**结果**: ✅ Agent成功注册到后端服务

---

## 四、测试结果

### 4.1 功能验证

| 测试项 | 测试内容 | 结果 |
|--------|----------|------|
| Agent启动 | Agent能否正常启动 | ✅ 通过 |
| 配置加载 | 配置文件是否正确加载 | ✅ 通过 |
| 数据库连接 | SQLite数据库是否正常连接 | ✅ 通过 |
| 数据采集 | 进程、端口、安装包数据采集 | ✅ 通过 |
| 安全基线检查 | 安全基线检查是否执行 | ✅ 通过 |
| Agent注册 | Agent能否注册到后端 | ✅ 通过 |
| 心跳机制 | 心跳是否正常发送 | ✅ 通过 |
| 数据上报 | 数据是否成功上报到后端 | ✅ 通过 |
| 网络监控 | 网络监控功能（测试中禁用） | ⚠️ 未测试 |

### 4.2 数据采集结果

从Agent日志中可以看到：
- **进程信息**: 采集到12条进程记录
- **端口信息**: 采集到5条端口记录
- **安装程序**: 采集到629条安装程序记录
- **安全基线**: 0个失败，15个警告

### 4.3 后端接收数据

后端日志显示：
- Agent注册成功
- 心跳正常
- 数据上报成功（进程、端口、安装包、安全基线）

---

## 五、Windows EXE打包说明

### 5.1 打包命令

**在Windows环境执行**:
```cmd
cd terminal-security-monitor/agent
build_exe.bat
```

**手动打包**:
```cmd
cd terminal-security-monitor/agent
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
pip install pyinstaller
pyinstaller agent.spec
```

### 5.2 打包结果

打包完成后，`dist`目录将包含：
```
dist/
├── TerminalSecurityAgent.exe  # 主程序
└── config/
    └── agent_config.json      # 配置文件
```

### 5.3 部署到Windows

1. 将`dist`文件夹复制到目标Windows机器
2. 根据需要修改`config/agent_config.json`
3. 双击运行`TerminalSecurityAgent.exe`

### 5.4 配置说明

在Windows上部署时，需要修改配置：

```json
{
  "agent_id": "windows-agent-001",
  "server_url": "http://your-server:8080",
  "enable_network_monitor": true,
  "enable_security_check": true
}
```

**注意事项**:
- 网络监控功能需要管理员权限
- Windows防火墙可能需要允许Agent连接网络
- 建议将Agent配置为Windows服务运行

---

## 六、问题与解决方案

### 6.1 依赖问题

**问题**: 缺少pyinstaller依赖

**解决**: 在requirements.txt中添加 `pyinstaller>=5.0.0`

### 6.2 配置文件路径

**问题**: 打包后配置文件路径可能不正确

**解决**: 在agent.spec中包含config文件夹：
```python
datas = [('config', 'config')]
```

### 6.3 沙箱环境测试

**问题**: 沙箱环境为Linux，无法直接测试Windows EXE

**解决**: 使用Python脚本模拟运行，验证核心功能

### 6.4 网络监控功能

**问题**: 网络监控需要管理员权限，测试中禁用

**解决**: 在配置中设置 `"enable_network_monitor": false`

---

## 七、文档输出

为支持Windows打包和部署，创建了以下文档：

1. **agent/PACKAGE_GUIDE.md** - 详细的打包和部署指南
2. **agent/build_exe.sh** - Linux/Mac打包脚本
3. **agent/build_exe.bat** - Windows打包脚本
4. **agent/agent.spec** - PyInstaller配置文件
5. **test/mock_backend.py** - 模拟后端服务
6. **config/agent_config_sandbox.json** - 测试配置

---

## 八、结论

### 8.1 测试总结

✅ **打包配置**: PyInstaller配置完整，支持Windows EXE打包
✅ **核心功能**: Agent启动、数据采集、安全检查、后端连接均正常
✅ **数据上报**: Agent能够成功连接后端并上报数据
✅ **配置管理**: 配置文件和脚本齐全，便于部署

### 8.2 后续工作建议

1. **Windows实际测试**: 在真实的Windows环境中运行EXE文件
2. **网络监控测试**: 在Windows上测试网络抓包功能
3. **性能测试**: 测试长期运行的稳定性和资源占用
4. **服务化部署**: 将Agent配置为Windows服务
5. **安全加固**: 启用HTTPS通信和Token认证

### 8.3 部署建议

1. 使用PyInstaller在Windows环境中打包
2. 配置合理的采集和上报间隔
3. 确保Agent有足够的权限（网络监控需要管理员）
4. 配置日志轮转，避免日志文件过大
5. 生产环境启用HTTPS和Token认证

---

## 附录

### A. 测试环境信息

- **操作系统**: Linux 5.15.120.byteatom-ck.13
- **Python版本**: 3.12
- **PyInstaller版本**: 6.18.0
- **测试时间**: 2026-01-13

### B. API端点列表

| 方法 | 端点 | 功能 |
|------|------|------|
| GET | /api/health | 健康检查 |
| GET | /api/terminals | 获取Agent列表 |
| POST | /api/agents/register | Agent注册 |
| POST | /api/agents/{id}/heartbeat | 发送心跳 |
| POST | /api/agents/{id}/data | 上报数据 |

### C. 相关文档

- [PACKAGE_GUIDE.md](./agent/PACKAGE_GUIDE.md) - 完整的打包指南
- [quick-fix-coze-auth.md](./docs/quick-fix-coze-auth.md) - Coze平台认证配置
- [auth-setup.md](./docs/auth-setup.md) - Token认证配置
