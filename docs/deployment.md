# 终端一体化安全监控系统 - 部署文档

本文档详细说明如何部署终端一体化安全监控系统。

## 系统架构

```
┌─────────────────┐
│  前端Web (Vue)  │  端口: 3000 (开发) / Nginx (生产)
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│ 后台服务         │  端口: 8080
│ (Spring Boot)   │
│   + MySQL       │  端口: 3306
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

## 环境要求

### 后台服务
- Java 17+
- MySQL 8.0+
- Maven 3.6+
- 2GB+ 内存

### 前端服务
- Node.js 18+
- Nginx (生产环境)
- 1GB+ 内存

### Agent
- Python 3.8+
- root权限
- 512MB+ 内存

## 部署步骤

### 一、数据库部署

#### 1. 安装MySQL

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install mysql-server

# CentOS/RHEL
sudo yum install mysql-server

# 启动MySQL服务
sudo systemctl start mysql
sudo systemctl enable mysql
```

#### 2. 创建数据库

```bash
mysql -u root -p
```

```sql
-- 创建数据库
CREATE DATABASE terminal_monitor DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户（可选）
CREATE USER 'monitor'@'%' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON terminal_monitor.* TO 'monitor'@'%';
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

### 二、后台服务部署

#### 1. 编译打包

```bash
cd backend
mvn clean package -DskipTests
```

#### 2. 修改配置

编辑 `src/main/resources/application.yml`：

```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/terminal_monitor?useUnicode=true&characterEncoding=utf8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
    username: root  # 或 monitor
    password: your_password
```

#### 3. 启动服务

```bash
# 方式1: 使用jar包运行
java -jar target/security-monitor-1.0.0.jar

# 方式2: 使用maven运行
mvn spring-boot:run

# 方式3: 后台运行
nohup java -jar target/security-monitor-1.0.0.jar > logs/app.log 2>&1 &
```

#### 4. 验证服务

```bash
curl http://localhost:8080/api/health
```

应该返回类似：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "UP",
    "timestamp": "2024-01-01T00:00:00",
    "service": "terminal-security-monitor"
  }
}
```

### 三、前端部署

#### 1. 安装依赖

```bash
cd frontend
npm install
```

#### 2. 修改API地址

编辑 `src/api/index.js`：

```javascript
const request = axios.create({
  baseURL: 'http://your-backend-server:8080/api',  // 修改为实际后台服务地址
  timeout: 10000
})
```

#### 3. 开发环境运行

```bash
npm run dev
```

访问: http://localhost:3000

#### 4. 生产构建

```bash
npm run build
```

#### 5. 使用Nginx部署

安装Nginx：

```bash
sudo apt install nginx
```

配置Nginx：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # API代理
    location /api {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

重启Nginx：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

### 四、Agent部署

#### 1. 安装Python依赖

```bash
cd agent
pip3 install -r requirements.txt
```

#### 2. 配置Agent

编辑 `config/agent_config.json`：

```json
{
  "agent_id": "agent-001",
  "server_url": "http://your-backend-server:8080",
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

#### 3. 启动Agent

```bash
# 必须以root权限运行
sudo python3 agent.py
```

#### 4. 后台运行（生产环境）

创建systemd服务文件：

```bash
sudo vim /etc/systemd/system/terminal-agent.service
```

内容：

```ini
[Unit]
Description=Terminal Security Agent
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/terminal-security-monitor/agent
ExecStart=/usr/bin/python3 /opt/terminal-security-monitor/agent/agent.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start terminal-agent
sudo systemctl enable terminal-agent
```

查看状态：

```bash
sudo systemctl status terminal-agent
```

## 生产环境建议

### 1. 使用HTTPS

#### 后台服务

修改 `application.yml`：

```yaml
server:
  port: 8443
  ssl:
    enabled: true
    key-store: classpath:keystore.p12
    key-store-password: your_password
    key-store-type: PKCS12
    key-alias: tomcat
```

#### 前端服务

使用Let's Encrypt免费证书：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 2. 防火墙配置

```bash
# 开放必要的端口
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 3306/tcp  # 如果MySQL需要远程访问

# 启用防火墙
sudo ufw enable
```

### 3. 数据库备份

创建备份脚本：

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/var/backups/terminal-monitor"
DATE=$(date +%Y%m%d_%H%M%S)
MYSQL_USER="root"
MYSQL_PASSWORD="your_password"
DB_NAME="terminal_monitor"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份数据库
mysqldump -u$MYSQL_USER -p$MYSQL_PASSWORD $DB_NAME | gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# 删除7天前的备份
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +7 -delete
```

设置定时任务：

```bash
sudo crontab -e
```

添加：

```
0 2 * * * /opt/scripts/backup.sh
```

### 4. 日志管理

#### 后台服务日志

使用logrotate管理日志：

```bash
sudo vim /etc/logrotate.d/terminal-monitor
```

内容：

```
/opt/terminal-monitor/backend/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
}
```

#### Agent日志

同上，配置Agent的日志轮转。

### 5. 监控告警

建议使用Prometheus + Grafana监控系统状态：

- 后台服务CPU、内存、JVM
- MySQL性能指标
- Agent在线状态
- 数据上报延迟

### 6. 高可用部署

#### MySQL主从复制

配置MySQL主从复制，实现数据备份和故障转移。

#### 后台服务集群

部署多个后台服务实例，使用Nginx负载均衡。

#### Agent注册中心

使用服务发现机制（如Consul、Eureka）管理Agent注册。

## 故障排查

### 1. 后台服务启动失败

检查日志：

```bash
tail -f logs/monitor-backend.log
```

常见问题：
- 数据库连接失败：检查MySQL是否启动，用户名密码是否正确
- 端口被占用：检查8080端口是否被其他程序占用

### 2. Agent无法连接服务器

检查：
- 网络连接：ping后台服务器
- 防火墙：检查端口是否开放
- 日志：tail -f agent.log

### 3. 前端无法访问API

检查：
- 后台服务是否正常启动
- API地址配置是否正确
- 浏览器控制台是否有错误

## 性能优化

### 1. 数据库优化

- 添加合适的索引
- 定期清理历史数据
- 使用连接池（HikariCP已配置）

### 2. 后台服务优化

- 调整JVM参数
- 使用缓存（Redis）
- 异步处理非核心功能

### 3. Agent优化

- 合理设置采集和上报间隔
- 减少不必要的数据采集
- 使用增量上报

## 安全加固

1. 使用HTTPS加密通信
2. Agent使用API Key认证
3. 定期更新系统和依赖包
4. 限制数据库远程访问
5. 使用防火墙限制访问
6. 定期审计日志

## 扩展功能

根据实际需求，可以考虑添加以下功能：

1. **用户认证和权限管理**: 使用Spring Security实现用户登录和权限控制
2. **告警通知**: 集成邮件、短信、企业微信等告警通知
3. **报表生成**: 定期生成安全报表
4. **漏洞扫描**: 集成漏洞扫描工具
5. **入侵检测**: 集成IDS/IPS系统
6. **日志审计**: 完整的审计日志系统

## 技术支持

如有问题，请查看各模块的README文档或提交Issue。

## 许可证

MIT License
