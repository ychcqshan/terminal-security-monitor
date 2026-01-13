# 终端一体化安全监控系统

## 项目概述

终端一体化安全监控系统是一个分布式安全监控解决方案，由终端Agent、后台服务和前端Web三部分组成，能够实时采集终端主机属性、构建安全基线、监控网络流量，并进行统一管理和可视化展示。

## 系统架构

```
┌─────────────────┐
│  前端Web (Vue)  │
└────────┬────────┘
         │ HTTP API
         ▼
┌─────────────────┐
│ 后台服务         │
│ (Spring Boot)   │
│   + MySQL       │
└────────┬────────┘
         │
         ├──────────┐
         │          │
         ▼          ▼
   ┌──────────┐ ┌──────────┐
   │  Agent 1 │ │  Agent N │
   │  (Python)│ │  (Python)│
   └──────────┘ └──────────┘
```

## 功能模块

### 终端Agent (Python)
- **系统信息采集**
  - 进程信息采集（进程名、PID、CPU、内存等）
  - 开放端口服务采集（端口号、进程、状态等）
  - 安装程序采集（软件包列表）
- **网络流量监控**
  - 实时抓包分析
  - 网络连接关系刻画
  - 流量统计
- **安全基线检查**
  - 基于规则的安全基线检查
  - 异常行为检测
- **数据存储**
  - SQLite本地存储
- **数据上报**
  - HTTP上报到后台服务器

### 后台服务 (Spring Boot)
- **Agent数据接收**
  - 接收各终端Agent上报的数据
  - 数据存储和索引
- **终端管理**
  - 终端注册和认证
  - 终端状态监控
  - 终端分组管理
- **安全基线管理**
  - 基线规则管理
  - 基线检查结果展示
- **数据分析**
  - 实时数据分析
  - 历史数据查询
- **告警管理**
  - 异常告警
  - 告警通知

### 前端Web (Vue.js)
- **终端列表**
  - 终端列表展示
  - 终端状态监控
- **网络拓扑**
  - 网络连接关系可视化
  - 流量统计图表
- **安全基线**
  - 基线规则配置
  - 基线检查结果
- **数据可视化**
  - 实时监控面板
  - 历史数据分析

## 技术栈

| 模块 | 技术栈 |
|------|--------|
| 终端Agent | Python 3.8+, SQLite, psutil, scapy |
| 后台服务 | Java 17+, Spring Boot 3.x, MySQL 8.0+ |
| 前端Web | Vue 3.x, Element Plus, ECharts |

## 项目结构

```
terminal-security-monitor/
├── agent/                      # 终端Agent
│   ├── agent.py               # 主程序
│   ├── config/                # 配置文件
│   ├── collectors/            # 数据采集模块
│   ├── storage/               # 数据存储模块
│   ├── reporter/              # 数据上报模块
│   ├── security/              # 安全基线检查模块
│   ├── requirements.txt       # Python依赖
│   └── README.md
├── backend/                   # 后台服务
│   ├── src/
│   │   ├── main/
│   │   │   ├── java/com/terminal/monitor/
│   │   │   │   ├── controller/    # 控制器
│   │   │   │   ├── service/       # 服务层
│   │   │   │   ├── model/         # 数据模型
│   │   │   │   ├── repository/    # 数据访问层
│   │   │   │   └── config/        # 配置类
│   │   │   └── resources/         # 资源文件
│   │   └── test/
│   ├── pom.xml
│   └── README.md
├── frontend/                  # 前端Web
│   ├── src/
│   │   ├── components/        # 组件
│   │   ├── views/             # 页面
│   │   ├── api/               # API接口
│   │   ├── router/            # 路由
│   │   └── store/             # 状态管理
│   ├── package.json
│   └── README.md
├── docs/                      # 文档
│   ├── deployment.md          # 部署文档
│   └── api.md                 # API文档
├── scripts/                   # 部署脚本
└── README.md
```

## 快速开始

### 1. 环境准备

- Python 3.8+
- Java 17+
- Node.js 18+
- MySQL 8.0+

### 2. 后台服务启动

```bash
cd backend
# 修改数据库配置
# 编辑 src/main/resources/application.yml
mvn clean install
mvn spring-boot:run
```

### 3. 前端Web启动

```bash
cd frontend
npm install
npm run dev
```

### 4. 终端Agent启动

```bash
cd agent
# 配置agent连接地址
# 编辑 config/agent_config.json
pip install -r requirements.txt
sudo python agent.py
```

## 配置说明

### Agent配置 (config/agent_config.json)
```json
{
  "server_url": "http://localhost:8080",
  "agent_id": "agent-001",
  "collect_interval": 60,
  "report_interval": 300,
  "enable_network_monitor": true
}
```

### 后台配置 (application.yml)
```yaml
server:
  port: 8080

spring:
  datasource:
    url: jdbc:mysql://localhost:3306/terminal_monitor
    username: root
    password: password

# Token认证配置
auth:
  # 允许的Token列表，多个Token用逗号分隔
  # 如果不配置或配置为空，则不进行Token验证（开发环境）
  # 生产环境建议配置Token
  tokens: ${AUTH_TOKENS:}
```

### Token认证配置

**开发环境（无认证）**：
```yaml
auth:
  tokens: ${AUTH_TOKENS:}  # 空值，不启用认证
```

**生产环境（启用认证）**：
```yaml
auth:
  tokens: ${AUTH_TOKENS:your-secure-token-here}
```

或通过环境变量：
```bash
export AUTH_TOKENS=your-secure-token-here
```

**前端Token配置**：
```bash
# .env.production
VUE_APP_AUTH_TOKEN=your-secure-token-here
```

或在浏览器LocalStorage中设置：
```javascript
localStorage.setItem('auth_token', 'your-secure-token-here')
```

详细配置说明请参考：[Token认证配置指南](docs/auth-setup.md)

## 安全基线规则

系统内置了多种安全基线检查规则：
- 异常端口开放
- 高权限进程运行
- 未知网络连接
- 敏感文件访问
- 系统配置违规

## 注意事项

1. **Agent需要root权限**：系统信息采集和网络抓包需要root权限
2. **网络监控**：抓包功能可能影响网络性能，建议在低峰期开启
3. **数据上报**：注意网络带宽，合理设置上报间隔
4. **生产部署**：
   - 建议使用HTTPS加密通信
   - 启用Token认证保护API
   - 使用强密码和安全的数据库配置
5. **云平台部署**：在Coze等平台部署时，需配置环境变量`AUTH_TOKENS`以启用Token认证

## 分阶段实现

### 第一阶段（当前）：原型项目
- 基本功能实现
- 核心模块开发
- 单机部署验证

### 第二阶段：生产环境
- 性能优化
- 安全加固
- 高可用部署
- 分布式扩展

## 许可证

MIT License

## 联系方式

如有问题，请提交Issue或联系开发团队。
