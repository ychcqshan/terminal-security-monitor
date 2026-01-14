# Windows EXE打包快速指南

## 快速打包（Windows环境）

### 1. 进入Agent目录
```cmd
cd terminal-security-monitor\agent
```

### 2. 运行打包脚本
```cmd
build_exe.bat
```

### 3. 查看结果
打包完成后，可执行文件位于 `dist\TerminalSecurityAgent.exe`

---

## 手动打包步骤

### 安装依赖
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install pyinstaller
```

### 执行打包
```cmd
pyinstaller agent.spec
```

---

## 部署到Windows

1. 复制 `dist` 文件夹到目标机器
2. 编辑 `config\agent_config.json`，配置服务器地址
3. 以管理员身份运行 `TerminalSecurityAgent.exe`

---

## 配置示例

`config\agent_config.json`:
```json
{
  "agent_id": "windows-agent-001",
  "server_url": "http://your-server:8080",
  "collect_interval": 60,
  "report_interval": 300,
  "enable_network_monitor": true,
  "enable_security_check": true
}
```

---

## 测试验证

详细测试报告请查看: [test-report-exe.md](./test-report-exe.md)

---

## 注意事项

- **管理员权限**: 网络监控需要管理员权限
- **防火墙**: 确保Windows防火墙允许Agent连接
- **杀毒软件**: 首次运行可能被杀毒软件误报，请添加到信任列表
- **配置文件**: 确保config文件夹和exe在同一目录

---

## 故障排查

### 问题: exe无法启动
- 检查是否以管理员身份运行
- 查看同目录下的日志文件

### 问题: 无法连接服务器
- 检查网络连接
- 检查config\agent_config.json中的server_url
- 检查服务器防火墙

### 问题: 数据采集不完整
- 某些功能需要管理员权限
- 检查日志文件中的错误信息
