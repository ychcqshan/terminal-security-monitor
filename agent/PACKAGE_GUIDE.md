# 终端安全监控Agent - Windows打包指南

## 概述

本指南说明如何将Python终端Agent打包为Windows可执行程序（.exe）。

## 系统要求

### 开发环境（打包机器）
- Python 3.8+
- Windows 10/11 (或Linux/Mac)
- PyInstaller 5.0+

### 运行环境（目标机器）
- Windows 10/11
- 无需安装Python
- 建议以管理员权限运行

## 打包步骤

### 方式1：使用打包脚本（推荐）

#### Windows环境

```cmd
cd terminal-security-monitor/agent
build_exe.bat
```

#### Linux/Mac环境

```bash
cd terminal-security-monitor/agent
chmod +x build_exe.sh
./build_exe.sh
```

### 方式2：手动打包

#### 1. 创建虚拟环境

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 2. 安装依赖

```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3. 使用PyInstaller打包

```cmd
pyinstaller agent.spec
```

或者使用简单命令：

```cmd
pyinstaller --onefile --name TerminalSecurityAgent --add-data "config;config" agent.py
```

#### 4. 查看结果

打包完成后，可执行文件位于 `dist/TerminalSecurityAgent.exe`

## 配置说明

### 1. 配置文件位置

打包后，配置文件位于：
```
dist/config/agent_config.json
```

### 2. 修改配置

编辑 `config/agent_config.json`：

```json
{
  "agent_id": "agent-001",
  "server_url": "http://your-server-ip:8080",
  "collect_interval": 60,
  "report_interval": 300,
  "heartbeat_interval": 60,
  "enable_network_monitor": false,
  "enable_security_check": true,
  "enable_data_storage": true,
  "storage_path": "agent_data.db",
  "log_level": "INFO",
  "max_retries": 3,
  "retry_delay": 5
}
```

**重要配置项：**

- `agent_id`: Agent唯一标识，建议使用机器名或MAC地址
- `server_url`: 后台服务器地址
- `collect_interval`: 数据采集间隔（秒）
- `report_interval`: 数据上报间隔（秒）
- `enable_network_monitor`: 是否启用网络监控（需要管理员权限）
- `enable_security_check`: 是否启用安全基线检查

## 部署步骤

### 1. 准备部署包

将以下文件打包：
```
dist/
├── TerminalSecurityAgent.exe
├── config/
│   └── agent_config.json
└── (其他依赖文件，PyInstaller会自动包含)
```

### 2. 复制到目标机器

将dist文件夹复制到目标机器的任意目录。

### 3. 配置Agent

根据目标环境修改 `config/agent_config.json`：
- 设置正确的 `server_url`
- 设置唯一的 `agent_id`

### 4. 运行Agent

**方式1：双击运行**

直接双击 `TerminalSecurityAgent.exe`

**方式2：命令行运行**

```cmd
TerminalSecurityAgent.exe
```

**方式3：后台运行（推荐生产环境）**

创建bat文件 `run_agent.bat`:
```cmd
@echo off
start /B TerminalSecurityAgent.exe > agent.log 2>&1
```

### 5. 验证运行

**查看日志：**

Agent会在同目录下生成日志文件，查看是否正常运行：
```cmd
type agent.log
```

**检查后台服务：**

访问后台服务，查看Agent是否注册成功：
```
http://your-server:8080/api/terminals
```

## 测试环境部署（沙箱）

### 1. 修改配置为测试配置

复制测试配置：
```cmd
copy config\agent_config_sandbox.json config\agent_config.json
```

或手动修改：
```json
{
  "agent_id": "test-agent-sandbox",
  "server_url": "http://localhost:8080",
  "collect_interval": 30,
  "report_interval": 60,
  "enable_network_monitor": false,
  "log_level": "DEBUG"
}
```

### 2. 启动后端服务

```bash
cd terminal-security-monitor/backend
mvn spring-boot:run
```

### 3. 运行Agent

```cmd
cd dist
TerminalSecurityAgent.exe
```

### 4. 验证

访问：`http://localhost:8080/api/terminals`

应该能看到测试Agent已注册。

## 常见问题

### Q1: 打包失败

**原因**：缺少依赖或权限问题

**解决**：
```cmd
# 以管理员权限运行
pip install -r requirements.txt --upgrade
```

### Q2: exe运行时找不到配置文件

**原因**：配置文件路径不正确

**解决**：
- 确保config文件夹在exe同级目录
- 检查config/agent_config.json是否存在

### Q3: 网络监控功能不可用

**原因**：缺少管理员权限

**解决**：
- 以管理员身份运行exe
- 或在配置中禁用网络监控：`"enable_network_monitor": false`

### Q4: Agent无法连接服务器

**原因**：服务器地址或防火墙配置

**解决**：
- 检查server_url是否正确
- 检查防火墙是否允许连接
- 查看Agent日志获取详细错误信息

### Q5: 打包后的文件太大

**原因**：PyInstaller包含了完整的Python环境

**解决**：
- 可以尝试使用`--exclude-module`排除不需要的模块
- 考虑使用虚拟环境减小体积

### Q6: 杀毒软件报毒

**原因**：PyInstaller打包的程序可能被误报

**解决**：
- 添加到信任列表
- 使用代码签名证书签名

## 高级配置

### 自定义图标

在 `agent.spec` 中设置：
```python
exe = EXE(
    ...
    icon='path/to/icon.ico',  # 添加自定义图标
    ...
)
```

### 隐藏控制台窗口

修改 `agent.spec`：
```python
exe = EXE(
    ...
    console=False,  # 改为False隐藏控制台
    ...
)
```

### 单文件打包

使用以下命令：
```cmd
pyinstaller --onefile --name TerminalSecurityAgent agent.py
```

### UPX压缩

PyInstaller默认使用UPX压缩，可以减小文件大小。

## 性能优化

1. **减少采集频率**：增加 `collect_interval` 和 `report_interval`
2. **禁用网络监控**：`enable_network_monitor: false`（抓包消耗资源）
3. **调整日志级别**：生产环境使用 `log_level: INFO` 或 `WARN`

## 安全建议

1. **HTTPS通信**：生产环境使用HTTPS协议
2. **Token认证**：配置后端Token认证
3. **配置加密**：敏感配置可加密存储
4. **权限控制**：限制Agent的文件系统访问权限
5. **定期更新**：保持Agent版本更新

## 打包文件清单

打包完成后，dist目录应包含：
- `TerminalSecurityAgent.exe` - 主程序
- `config/agent_config.json` - 配置文件
- (其他运行时依赖)

## 日志位置

Agent日志位于：
- Windows: `%APPDATA%\TerminalSecurityAgent\logs\` 或当前目录
- Linux: `~/.terminal-agent/logs/` 或当前目录

## 许可证

MIT License
