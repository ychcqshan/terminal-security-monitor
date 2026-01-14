# 快速修复指南：Coze平台部署认证问题

## 问题现象

在Coze平台部署后，访问生产环境链接返回：
```
Authentication failed: invalid token or insufficient permissions
```

## 根本原因

Coze平台的网关层要求API请求携带有效的认证Token，但当前项目未配置Token认证机制。

## 解决方案（三选一）

### 方案1：配置环境变量（推荐）

**步骤1：生成安全Token**

在本地执行以下命令生成随机Token：

```bash
openssl rand -base64 32
```

输出示例：
```
aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
```

**步骤2：配置后端环境变量**

在Coze后台服务的部署配置中，添加环境变量：

```
AUTH_TOKENS=aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
```

**步骤3：配置前端环境变量**

在Coze前端服务的部署配置中，添加环境变量：

```
VUE_APP_AUTH_TOKEN=aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
```

**步骤4：重新部署**

重新部署前后端服务。

**步骤5：验证**

访问生产环境链接，应该可以正常使用。

---

### 方案2：使用平台提供的Token

如果Coze平台提供了认证Token：

**步骤1：获取平台Token**

从Coze平台的部署文档或配置中获取认证Token。

**步骤2：配置后端**

在Coze后台服务配置中添加：
```
AUTH_TOKENS=<platform-provided-token>
```

**步骤3：配置前端**

在Coze前端服务配置中添加：
```
VUE_APP_AUTH_TOKEN=<platform-provided-token>
```

**步骤4：重新部署并验证**

---

### 方案3：通过浏览器LocalStorage设置（临时）

**注意**：此方案仅用于临时测试，生产环境不推荐。

**步骤1：配置后端**

同方案1的步骤2。

**步骤2：部署后端**

重新部署后端服务。

**步骤3：在浏览器设置Token**

1. 访问生产环境前端链接
2. 打开浏览器开发者工具（F12）
3. 切换到Console标签
4. 执行以下命令：

```javascript
localStorage.setItem('auth_token', 'aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=')
```

**步骤4：刷新页面**

刷新页面，应该可以正常访问。

---

## 验证是否成功

### 方法1：浏览器控制台

1. 打开浏览器开发者工具（F12）
2. 切换到Network标签
3. 刷新页面
4. 查看API请求的Headers，确认包含：
   ```
   Authorization: Bearer aB3xY9zPqLmNkRsTuVwXyZ1aB2cD3eF4gH5iJ6kL7mN8oP9qR=
   ```

### 方法2：查看响应

1. 打开浏览器开发者工具（F12）
2. 切换到Console标签
3. 刷新页面
4. 如果没有401错误，说明认证成功

### 方法3：功能测试

1. 尝试访问"监控面板"页面
2. 尝试查看"终端列表"
3. 尝试查看"告警管理"

如果以上功能都能正常访问，说明认证配置成功。

---

## 常见问题

### Q1：配置后仍然返回401错误

**排查步骤**：

1. 检查后端环境变量是否正确设置：
   ```bash
   # 在Coze后台查看环境变量
   echo $AUTH_TOKENS
   ```

2. 检查前端环境变量是否正确设置：
   ```bash
   # 在Coze前端查看环境变量
   echo $VUE_APP_AUTH_TOKEN
   ```

3. 确保前后端使用相同的Token

4. 重启前后端服务

### Q2：Token格式错误

**正确格式**：
```
Authorization: Bearer <token>
```

**错误格式**：
- 缺少Bearer前缀
- Token前后有多余空格
- Token包含特殊字符未编码

### Q3：Coze平台不支持环境变量

如果Coze平台不支持在部署配置中设置环境变量，可以：

1. 在代码中直接配置Token（不推荐）
2. 使用方案3（LocalStorage）
3. 联系Coze平台支持团队

---

## 安全建议

1. **使用强Token**：Token长度至少32位，包含大小写字母、数字和特殊字符
2. **定期更换Token**：建议每3-6个月更换一次
3. **HTTPS传输**：生产环境务必使用HTTPS
4. **不要硬编码Token**：避免将Token硬编码在代码中
5. **环境隔离**：开发、测试、生产使用不同的Token

---

## 代码变更说明

本次修复添加了以下文件：

1. **后端**：
   - `SecurityConfig.java` - Token配置类
   - `TokenAuthenticationFilter.java` - Token认证过滤器
   - `FilterConfig.java` - 过滤器注册配置
   - `CorsConfig.java` - 更新CORS配置支持认证头

2. **前端**：
   - `api/index.js` - 更新API调用，添加Token传递

3. **配置**：
   - `application.yml` - 添加Token认证配置

4. **文档**：
   - `docs/auth-setup.md` - Token认证配置指南
   - `docs/auth-test.md` - Token认证测试指南
   - `README.md` - 更新项目说明

---

## 需要帮助？

如果按照以上步骤操作后问题仍未解决，请：

1. 查看后端日志：`logs/monitor-backend.log`
2. 查看浏览器控制台的错误信息
3. 确认Coze平台的部署配置
4. 提供详细的错误日志和配置信息以便进一步排查
