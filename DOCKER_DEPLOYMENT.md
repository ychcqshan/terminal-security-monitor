# 终端安全监控系统 - Docker 部署指南

## 概述

本文档介绍如何使用 Docker 和 Docker Compose 部署终端安全监控系统。系统包含以下组件：

- **MySQL 8.0**: 数据存储
- **Backend**: Java Spring Boot 后端服务（端口 8080）
- **Frontend**: Vue.js 前端服务（端口 80）

## 前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少 2GB 可用内存
- 至少 5GB 可用磁盘空间

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd terminal-security-monitor
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，修改必要的配置
vim .env
```

**重要配置项：**

```bash
# 数据库配置（生产环境请修改默认密码）
MYSQL_ROOT_PASSWORD=your_strong_password
MYSQL_DATABASE=security_monitor
MYSQL_USER=monitor_user
MYSQL_PASSWORD=your_user_password

# Token 认证配置（生产环境必填）
AUTH_TOKENS=your_token_1,your_token_2,your_token_3

# 关闭 SQL 日志（生产环境建议关闭）
SPRING_JPA_SHOW_SQL=false

# 根据服务器内存调整 JVM 配置
JAVA_OPTS=-Xms1g -Xmx2g -XX:+UseG1GC
```

### 3. 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mysql
```

### 4. 验证部署

```bash
# 检查后端健康状态
curl http://localhost:8080/api/health

# 访问前端界面
# 浏览器打开: http://your-server-ip
```

## 服务访问

| 服务 | 端口 | 访问地址 |
|------|------|----------|
| 前端 | 80 | http://localhost |
| 后端 API | 8080 | http://localhost:8080/api |
| MySQL | 3306 | localhost:3306 |
| H2 控制台 | 8080 | http://localhost:8080/h2-console |

## 常用命令

### 服务管理

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose stop

# 重启服务
docker-compose restart

# 停止并删除容器
docker-compose down

# 停止并删除容器、网络、卷
docker-compose down -v
```

### 构建镜像

```bash
# 重新构建并启动
docker-compose up -d --build

# 仅构建特定服务
docker-compose build backend
docker-compose build frontend

# 构建时不使用缓存
docker-compose build --no-cache
```

### 日志查看

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看最近 100 行日志
docker-compose logs --tail=100 -f

# 查看特定时间段日志
docker-compose logs --since="2024-01-01T00:00:00" --until="2024-01-02T00:00:00"
```

### 进入容器

```bash
# 进入后端容器
docker-compose exec backend sh

# 进入前端容器
docker-compose exec frontend sh

# 进入 MySQL 容器
docker-compose exec mysql bash

# 连接 MySQL 数据库
docker-compose exec mysql mysql -u monitor_user -p security_monitor
```

## 生产环境部署建议

### 1. 安全配置

- 修改所有默认密码
- 配置 HTTPS（使用 Let's Encrypt 或自签名证书）
- 启用 Token 认证（配置 AUTH_TOKENS）
- 限制数据库端口访问（不要映射到 3306，仅允许内部网络访问）
- 配置防火墙规则

### 2. 性能优化

```bash
# 根据服务器配置调整 JVM 参数
JAVA_OPTS=-Xms2g -Xmx4g -XX:+UseG1GC -XX:MaxGCPauseMillis=200 -XX:+HeapDumpOnOutOfMemoryError

# MySQL 配置优化（创建 custom.cnf）
# 参考: docker/mysql/custom.cnf
```

### 3. 数据备份

```bash
# 备份 MySQL 数据
docker-compose exec mysql mysqldump -u monitor_user -p security_monitor > backup_$(date +%Y%m%d).sql

# 恢复 MySQL 数据
docker-compose exec -T mysql mysql -u monitor_user -p security_monitor < backup_20240101.sql
```

### 4. 日志管理

```bash
# 配置日志轮转（在 docker-compose.yml 中添加）
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

### 5. 监控告警

- 使用 Prometheus + Grafana 监控服务状态
- 配置健康检查告警
- 监控磁盘、内存、CPU 使用率

## 故障排查

### 1. 服务无法启动

```bash
# 查看详细日志
docker-compose logs backend
docker-compose logs frontend
docker-compose logs mysql

# 检查容器状态
docker-compose ps

# 检查端口占用
netstat -tlnp | grep -E '80|443|8080|3306'
```

### 2. 数据库连接失败

```bash
# 检查 MySQL 健康状态
docker-compose ps mysql

# 测试数据库连接
docker-compose exec backend sh
wget -O- http://mysql:3306

# 检查环境变量
docker-compose exec backend env | grep MYSQL
```

### 3. 前端无法访问后端

```bash
# 检查网络连接
docker-compose exec frontend ping backend

# 检查 Nginx 配置
docker-compose exec frontend cat /etc/nginx/conf.d/default.conf

# 检查后端健康状态
curl http://localhost:8080/api/health
```

### 4. 内存不足

```bash
# 检查容器资源使用
docker stats

# 调整内存限制（在 docker-compose.yml 中添加）
deploy:
  resources:
    limits:
      memory: 2G
    reservations:
      memory: 512M
```

## 更新部署

```bash
# 1. 拉取最新代码
git pull origin main

# 2. 重新构建并启动
docker-compose up -d --build

# 3. 清理旧镜像
docker image prune -f

# 4. 验证更新
docker-compose ps
curl http://localhost:8080/api/health
```

## 卸载

```bash
# 停止并删除所有容器、网络、卷
docker-compose down -v

# 删除镜像
docker rmi terminal-security-backend terminal-security-frontend

# 删除备份文件（如果有）
rm -rf backup_*.sql
```

## 架构图

```
┌─────────────────────────────────────────┐
│           Nginx (Frontend)              │
│              Port: 80/443               │
└──────────────┬──────────────────────────┘
               │
               │ proxy_pass /api
               ▼
┌─────────────────────────────────────────┐
│      Spring Boot Backend                │
│              Port: 8080                 │
└──────────────┬──────────────────────────┘
               │
               │ JDBC
               ▼
┌─────────────────────────────────────────┐
│           MySQL 8.0                     │
│              Port: 3306                 │
└─────────────────────────────────────────┘
```

## 附录

### A. 环境变量完整列表

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| MYSQL_ROOT_PASSWORD | root123456 | MySQL root 密码 |
| MYSQL_DATABASE | security_monitor | 数据库名称 |
| MYSQL_USER | monitor_user | 数据库用户名 |
| MYSQL_PASSWORD | monitor_password | 数据库密码 |
| SPRING_JPA_SHOW_SQL | true | 是否显示 SQL 日志 |
| AUTH_TOKENS | - | API 认证 Token 列表 |
| JAVA_OPTS | -Xms512m -Xmx1024m | JVM 参数 |

### B. 端口映射

| 容器端口 | 宿主机端口 | 协议 | 说明 |
|----------|------------|------|------|
| 80 | 80 | HTTP | 前端访问 |
| 443 | 443 | HTTPS | 前端访问（SSL） |
| 8080 | 8080 | HTTP | 后端 API |
| 3306 | 3306 | TCP | MySQL 数据库 |

### C. 持久化卷

| 卷名 | 容器路径 | 说明 |
|------|----------|------|
| mysql-data | /var/lib/mysql | MySQL 数据文件 |
| backend-logs | /app/logs | 后端日志文件 |

### D. 健康检查

所有服务都配置了健康检查：

- **MySQL**: 每 10 秒检查一次，超时 5 秒
- **Backend**: 每 30 秒检查一次，超时 10 秒
- **Frontend**: 每 30 秒检查一次，超时 5 秒

## 技术支持

如遇问题，请查看日志或提交 Issue。
