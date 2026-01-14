# Token认证配置指南

## 概述

为了支持Coze等云平台的部署要求，系统已添加Token认证机制。该机制支持灵活配置，可以根据环境动态启用或禁用。

## 工作原理

### 后端认证流程

1. **Token验证**：系统从环境变量`AUTH_TOKENS`读取允许的Token列表
2. **请求拦截**：`TokenAuthenticationFilter`拦截所有`/api/*`的请求
3. **Token提取**：从以下位置提取Token：
   - HTTP Header: `Authorization: Bearer <token>`
   - URL Query Parameter: `?token=<token>`
4. **验证**：检查Token是否在允许列表中
5. **结果**：
   - Token有效：允许访问
   - Token无效或缺失：返回401错误

### 前端认证流程

1. **Token获取**：从以下优先级获取Token：
   - LocalStorage中的`auth_token`
   - 环境变量`VUE_APP_AUTH_TOKEN`
2. **请求拦截**：所有API请求自动添加`Authorization: Bearer <token>`头
3. **错误处理**：401错误时在控制台输出提示

## 配置说明

### 后端配置

在`application.yml`中配置：

```yaml
# Token认证配置
auth:
  # 允许的Token列表，多个Token用逗号分隔
  # 如果不配置或配置为空，则不进行Token验证（开发环境）
  # 生产环境建议配置Token
  tokens: ${AUTH_TOKENS:your-secure-token-here,another-token}
```

**环境变量方式**（推荐用于生产）：

```bash
export AUTH_TOKENS=your-secure-token-here,another-token
```

**Docker部署**：

```bash
docker run -e AUTH_TOKENS=your-secure-token-here ... your-image
```

**Kubernetes部署**：

```yaml
env:
  - name: AUTH_TOKENS
    value: "your-secure-token-here,another-token"
```

### 前端配置

**方式1：环境变量**

创建`.env.production`文件：

```bash
VUE_APP_AUTH_TOKEN=your-secure-token-here
```

**方式2：LocalStorage**

在浏览器控制台执行：

```javascript
localStorage.setItem('auth_token', 'your-secure-token-here')
```

**方式3：代码中设置**

```javascript
// 在main.js或入口文件中
import api from './api'

api.setToken('your-secure-token-here')
```

## 使用场景

### 场景1：开发环境（无认证）

```yaml
auth:
  tokens: ${AUTH_TOKENS:}  # 空值，不启用认证
```

前端无需配置Token。

### 场景2：生产环境（固定Token）

```yaml
auth:
  tokens: ${AUTH_TOKENS:prod-secure-token-12345}
```

前端通过环境变量配置：

```bash
VUE_APP_AUTH_TOKEN=prod-secure-token-12345
```

### 场景3：多租户（多个Token）

```yaml
auth:
  tokens: ${AUTH_TOKENS:token1,token2,token3}
```

不同客户端使用不同的Token。

## Coze平台部署

### 方式1：使用环境变量

在Coze部署配置中添加环境变量：

```
AUTH_TOKENS=your-coze-token-here
```

前端也配置相同的Token：

```bash
VUE_APP_AUTH_TOKEN=your-coze-token-here
```

### 方式2：使用平台提供的Token

如果Coze平台提供认证Token，可以：

1. 从平台获取Token
2. 在后端配置中添加该Token
3. 前端通过LocalStorage设置该Token

## 安全建议

1. **使用强Token**：Token应足够复杂，建议32位以上随机字符串
2. **定期更换**：定期更换Token以增强安全性
3. **环境隔离**：开发、测试、生产使用不同的Token
4. **HTTPS传输**：生产环境务必使用HTTPS
5. **限制来源**：结合CORS和IP白名单使用

## 生成安全Token

```bash
# 使用openssl生成32字节随机Token
openssl rand -base64 32

# 或使用Python
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# 或使用Node.js
node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
```

## 故障排查

### 401错误：Authentication failed

**原因**：
- 后端启用了Token验证，但前端未提供Token
- 提供的Token不正确
- Token格式错误（应为`Bearer <token>`）

**解决方法**：
1. 检查后端`auth.tokens`配置
2. 检查前端Token配置
3. 打开浏览器控制台查看请求头

### CORS错误

**原因**：
- 跨域请求被阻止

**解决方法**：
1. 确保后端CORS配置正确
2. 检查后端是否暴露了`Authorization`头

### Token不生效

**原因**：
- 后端未重新加载配置
- 环境变量未正确设置

**解决方法**：
1. 重启后端服务
2. 检查环境变量是否正确设置
3. 查看后端日志
