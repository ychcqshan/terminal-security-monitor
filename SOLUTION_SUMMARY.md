# Agent连接问题解决方案总结

## 📋 问题状态

### 原始需求
在生产环境终端运行Agent，连接到沙箱中的Mock后端服务。

### 当前问题
❌ **Agent无法连接到沙箱后端服务**

**错误信息**:
```
心跳失败: HTTPConnectionPool(host='9.128.162.235', port=8080):
Max retries exceeded with url: /api/agents/test-agent-sandbox/heartbeat
(Caused by ConnectTimeoutError(<HTTPConnection(host='9.128.162.235', port=8080)>,
'Connection to 9.128.162.235 timed out. (connect timeout=30)'))
```

### 根本原因分析

沙箱环境网络配置：
- **内网IP**: 9.128.162.235:8080
  - ✅ 沙箱内部可访问
  - ❌ 外部无法访问（跨网络隔离）

- **公网IP**: 115.190.93.94:8080
  - ❌ 防火墙/安全组阻止了8080端口的入站连接
  - 需要云服务商开放端口才能使用

**网络架构图**:
```
┌─────────────┐         ┌─────────────┐
│  生产终端    │         │   沙箱环境   │
│             │         │             │
│  ┌───────┐  │  X ✗    │  ┌───────┐  │
│  │ Agent │──┼────────→│  │Backend│  │
│  └───────┘  │  网络不通 │  │(PID1525)││
└─────────────┘         └─────────────┘
     外部网络              内网隔离
```

---

## ✅ 推荐解决方案

### 方案1: 生产环境本地部署Mock后端 ⭐⭐⭐⭐⭐

**优点**:
- ✅ 最简单快速
- ✅ 无需网络配置
- ✅ 无需依赖沙箱
- ✅ 适合测试和开发

**步骤**:

1. **下载部署包**
   ```bash
   # 位置: terminal-security-monitor/production_package/
   tar -xzf terminal-monitor-production.tar.gz
   ```

2. **一键部署**
   ```bash
   cd production_package
   ./deploy.sh
   ```

3. **配置Agent**
   ```json
   {
     "agent_id": "local-agent-001",
     "server_url": "http://localhost:8080"
   }
   ```

4. **启动Agent**
   ```bash
   python3 agent.py --config config/agent_config_local.json
   ```

**详细文档**: [production_package/README.md](production_package/README.md)

**架构图**:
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
│  │(localhost) │  │
│  └───────────┘  │
└─────────────────┘
```

---

### 方案2: 开放云防火墙端口

**前提**: 您有云服务商的控制台权限

**步骤**:

1. 登录云服务商控制台
2. 找到实例的安全组/防火墙规则
3. 添加入站规则:
   - 协议: TCP
   - 端口: 8080
   - 源IP: 0.0.0.0/0 或生产终端的IP段
4. 应用规则

5. **测试连接**
   ```bash
   curl http://115.190.93.94:8080/api/health
   ```

6. **配置Agent**
   ```json
   {
     "agent_id": "production-agent-001",
     "server_url": "http://115.190.93.94:8080"
   }
   ```

**优点**:
- ✅ 可以集中管理多个Agent
- ✅ 真实的分布式架构

**缺点**:
- ❌ 需要云服务商权限
- ❌ 安全风险（暴露端口）

---

### 方案3: SSH端口转发

**前提**: 可以SSH到沙箱环境

**步骤**:

在生产终端上执行:
```bash
ssh -L 8080:localhost:8080 user@115.190.93.94 -N -f
```

**配置Agent**:
```json
{
  "agent_id": "production-agent-001",
  "server_url": "http://localhost:8080"
}
```

**优点**:
- ✅ 安全（SSH加密）
- ✅ 无需开放防火墙

**缺点**:
- ❌ 需要SSH连接
- ❌ SSH断开后需要重新连接

---

### 方案4: 使用隧道服务 (ngrok/frp)

**步骤**:

在沙箱中安装ngrok:
```bash
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update && sudo apt install ngrok

# 启动隧道
ngrok http 8080
```

会生成一个公网地址，如: `https://abc123.ngrok.io`

**配置Agent**:
```json
{
  "agent_id": "production-agent-001",
  "server_url": "https://abc123.ngrok.io"
}
```

**优点**:
- ✅ 无需配置防火墙
- ✅ 快速获取公网访问

**缺点**:
- ❌ 需要安装额外工具
- ❌ 免费版有限制

---

## 🎯 方案对比

| 方案 | 复杂度 | 依赖 | 安全性 | 推荐度 |
|------|--------|------|--------|--------|
| 本地部署 | ⭐ | 无 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 开放防火墙 | ⭐⭐⭐ | 云权限 | ⭐⭐ | ⭐⭐⭐ |
| SSH转发 | ⭐⭐ | SSH | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| ngrok隧道 | ⭐⭐⭐⭐ | ngrok | ⭐⭐⭐ | ⭐⭐⭐ |

---

## 📦 快速开始（推荐）

### 使用生产部署包

```bash
# 1. 下载并解压
tar -xzf terminal-monitor-production.tar.gz

# 2. 进入目录
cd production_package

# 3. 一键部署
./deploy.sh

# 4. 配置Agent（使用 localhost:8080）
# 5. 启动Agent
```

---

## 📊 验证部署

```bash
# 测试后端服务
curl http://localhost:8080/api/health

# 查看Agent日志
tail -f agent.log

# 查看后端日志
tail -f backend.log

# 查看已注册Agent
curl http://localhost:8080/api/terminals
```

---

## 📞 需要帮助？

如果您选择某个方案后仍遇到问题，请提供：
1. 使用的方案编号
2. 错误日志
3. 网络环境说明（是否可访问外网、是否有云权限等）

---

## ✅ 总结

**最简单快速**: 方案1（本地部署Mock后端）
**最适合生产**: 方案2（开放防火墙端口，集中管理）
**最安全**: 方案3（SSH端口转发）

**推荐从方案1开始测试，验证功能后再考虑其他方案！**
