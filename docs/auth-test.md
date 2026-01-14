# Token认证测试指南

## 测试场景

### 场景1：无认证模式（默认）

**配置**：
```yaml
auth:
  tokens: ${AUTH_TOKENS:}  # 空值
```

**测试步骤**：

1. 启动后端服务：
```bash
cd terminal-security-monitor/backend
mvn spring-boot:run
```

2. 测试API（无需Token）：
```bash
curl http://localhost:8080/api/health
```

**预期结果**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "UP",
    "timestamp": "...",
    "service": "terminal-security-monitor"
  }
}
```

### 场景2：Token认证模式

**配置**：
```yaml
auth:
  tokens: ${AUTH_TOKENS:test-token-12345}
```

或者设置环境变量：
```bash
export AUTH_TOKENS=test-token-12345
```

**测试步骤**：

1. 重启后端服务

2. 测试无Token访问（应该失败）：
```bash
curl http://localhost:8080/api/health
```

**预期结果**：
```json
{
  "code": 401,
  "message": "Authentication failed: invalid token or insufficient permissions",
  "data": null
}
```

3. 测试使用Header传递Token（应该成功）：
```bash
curl -H "Authorization: Bearer test-token-12345" http://localhost:8080/api/health
```

4. 测试使用Query参数传递Token（应该成功）：
```bash
curl "http://localhost:8080/api/health?token=test-token-12345"
```

5. 测试错误的Token（应该失败）：
```bash
curl -H "Authorization: Bearer wrong-token" http://localhost:8080/api/health
```

### 场景3：前端Token配置

**方式1：环境变量**

创建 `.env.production` 文件：
```bash
VUE_APP_AUTH_TOKEN=test-token-12345
```

**方式2：LocalStorage**

在浏览器控制台执行：
```javascript
localStorage.setItem('auth_token', 'test-token-12345')
```

然后刷新页面。

### 场景4：Coze平台部署

**步骤**：

1. 生成安全Token：
```bash
openssl rand -base64 32
# 输出示例: aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
```

2. 在Coze部署配置中添加环境变量：
```
AUTH_TOKENS=aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
```

3. 前端配置相同Token：
```bash
# .env.production
VUE_APP_AUTH_TOKEN=aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
```

4. 重新部署并测试

## 验证检查清单

- [ ] 后端服务能正常启动
- [ ] 无Token模式下，API可正常访问
- [ ] Token模式下，无Token请求返回401
- [ ] Token模式下，有效Token请求成功
- [ ] Token模式下，无效Token请求返回401
- [ ] 前端能正常传递Token
- [ ] 前端能正常调用API
- [ ] Token格式支持Header和Query参数
- [ ] CORS配置正确，支持Authorization头
- [ ] 多Token场景下，任一有效Token都能通过

## 常见问题

### 问题1：Token配置不生效

**检查**：
```bash
# 查看后端日志，确认Token配置
grep "tokens" logs/monitor-backend.log
```

**解决**：重启后端服务，确保环境变量正确设置

### 问题2：前端无法调用API

**检查**：
1. 打开浏览器开发者工具 -> Network
2. 查看请求是否包含`Authorization`头
3. 查看响应状态码

**解决**：
- 检查Token是否正确设置在LocalStorage或环境变量中
- 检查后端日志，确认Token是否有效

### 问题3：CORS错误

**症状**：浏览器控制台显示CORS错误

**解决**：
- 确保后端CorsConfig正确配置
- 确保后端暴露了`Authorization`头

## 性能测试

使用ab工具进行压力测试：

```bash
# 安装ab工具
sudo apt install apache2-utils

# 无Token模式（1000请求，10并发）
ab -n 1000 -c 10 http://localhost:8080/api/health

# Token模式（1000请求，10并发）
ab -n 1000 -c 10 -H "Authorization: Bearer test-token-12345" http://localhost:8080/api/health
```

## 安全性测试

1. **Token强度**：确保Token足够复杂
2. **Token泄露**：不要在前端代码中硬编码Token
3. **HTTPS**：生产环境必须使用HTTPS
4. **Token轮换**：定期更换Token
