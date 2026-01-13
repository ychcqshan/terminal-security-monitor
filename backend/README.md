# 终端安全监控后台服务

基于Spring Boot的后台服务，负责接收Agent上报的数据，提供数据查询和管理API。

## 功能特性

- Agent注册和心跳管理
- 数据接收和存储
- 终端管理
- 数据查询API
- 告警管理
- 安全基线管理

## 环境要求

- Java 17+
- MySQL 8.0+
- Maven 3.6+

## 安装部署

### 1. 创建数据库

```sql
CREATE DATABASE terminal_monitor DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 修改配置

编辑 `src/main/resources/application.yml`，修改数据库配置：

```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/terminal_monitor?useUnicode=true&characterEncoding=utf8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
    username: root
    password: your_password
```

### 3. 编译运行

```bash
mvn clean package
java -jar target/security-monitor-1.0.0.jar
```

或使用Maven直接运行：

```bash
mvn spring-boot:run
```

### 4. 访问服务

服务启动后，访问：http://localhost:8080

## API文档

### 健康检查

```
GET /api/health
```

### Agent管理

- Agent注册
  ```
  POST /api/agents/register
  ```

- Agent心跳
  ```
  POST /api/agents/{agentId}/heartbeat
  ```

- 上报数据
  ```
  POST /api/agents/{agentId}/data
  ```

### 终端管理

- 获取所有终端
  ```
  GET /api/terminals
  ```

- 获取终端详情
  ```
  GET /api/terminals/{agentId}
  ```

- 获取进程信息
  ```
  GET /api/terminals/{agentId}/processes
  ```

- 获取端口信息
  ```
  GET /api/terminals/{agentId}/ports
  ```

- 获取网络拓扑
  ```
  GET /api/terminals/{agentId}/network-topology
  ```

- 获取安全基线检查结果
  ```
  GET /api/terminals/{agentId}/security-baseline
  ```

### 告警管理

- 获取所有告警
  ```
  GET /api/terminals/alerts/all
  ```

- 获取未解决告警
  ```
  GET /api/terminals/alerts/open
  ```

- 解决告警
  ```
  PUT /api/terminals/alerts/{alertId}/resolve
  ```

## 数据库表结构

- agents: Agent信息
- processes: 进程信息
- ports: 端口信息
- packages: 安装程序信息
- network_topology: 网络拓扑
- traffic_stats: 流量统计
- security_baseline: 安全基线检查结果
- alerts: 告警信息

## 开发说明

### 添加新的API

1. 在Controller中添加方法
2. 在Service中实现业务逻辑
3. 在Repository中添加数据访问方法

### 添加新的实体

1. 创建Model类
2. 创建Repository接口
3. 在Controller中添加访问方法

## 许可证

MIT License
