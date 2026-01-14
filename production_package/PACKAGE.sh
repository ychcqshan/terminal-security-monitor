#!/bin/bash
# 打包生产部署文件

echo "正在创建部署包..."

# 创建压缩包
tar -czf terminal-monitor-production.tar.gz \
    production_package/README.md \
    production_package/mock_backend.py \
    production_package/start_backend.sh \
    production_package/start_backend.bat \
    production_package/deploy.sh \
    production_package/agent_config_local.json

echo "✅ 部署包已创建: terminal-monitor-production.tar.gz"
echo ""
echo "使用方法:"
echo "  1. 上传到生产服务器: scp terminal-monitor-production.tar.gz user@server:/opt/"
echo "  2. 解压: tar -xzf terminal-monitor-production.tar.gz"
echo "  3. 进入目录: cd production_package"
echo "  4. 部署: ./deploy.sh"
