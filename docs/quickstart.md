# 快速开始指南

本指南帮助您在5分钟内快速启动终端一体化安全监控系统。

## 前提条件

确保您已经安装了以下软件：

- Java 17+
- Python 3.8+
- MySQL 8.0+
- Node.js 18+
- Maven 3.6+

## 快速启动

### 第一步：启动数据库

```bash
# 启动MySQL服务
sudo systemctl start mysql

# 创建数据库
mysql -u root -p
```

```sql
CREATE DATABASE terminal_monitor DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### 第二步：启动后台服务

```bash
cd terminal-security-monitor/backend

# 修改数据库配置
vim src/main/resources/application.yml
# 修改 datasource.username 和 datasource.password

# 启动服务
mvn spring-boot:run
```

后台服务将在 http://localhost:8080 启动

### 第三步：启动前端

```bash
cd terminal-security-monitor/frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将在 http://localhost:3000 启动

### 第四步：启动Agent

```bash
cd terminal-security-monitor/agent

# 安装依赖
pip3 install -r requirements.txt

# 修改配置
vim config/agent_config.json
# 确认 server_url 为 "http://localhost:8080"

# 启动Agent（需要root权限）
sudo python3 agent.py
```

## 验证系统

### 1. 访问前端

打开浏览器，访问：http://localhost:3000

### 2. 查看终端

- 点击"终端管理"菜单
- 您应该能看到刚启动的Agent

### 3. 查看监控数据

- 点击终端列表中的"查看详情"
- 可以看到进程、端口、安装程序等信息

### 4. 查看网络拓扑

- 点击"网络拓扑"菜单
- 选择Agent查看网络连接关系

### 5. 查看安全基线

- 点击"安全基线"菜单
- 查看Agent的安全基线检查结果

## 下一步

- 查看[完整部署文档](./deployment.md)了解生产环境部署
- 查看各模块README了解详细配置
- 根据实际需求定制开发

## 常见问题

### Q: 数据库连接失败

A: 检查MySQL是否启动，用户名密码是否正确

### Q: Agent无法注册

A: 检查后台服务是否启动，server_url配置是否正确

### Q: 前端无法访问API

A: 检查后台服务是否启动，浏览器控制台是否有错误

## 获取帮助

- 查看各模块README文档
- 提交Issue反馈问题
- 参考完整部署文档

祝你使用愉快！
