#!/bin/bash
# Mock后端服务启动脚本（生产环境）

echo "=========================================="
echo "终端安全监控 - Mock后端服务"
echo "=========================================="
echo ""
echo "正在启动后端服务..."
echo "服务地址: http://localhost:8080"
echo ""

# 检查8080端口是否被占用
if lsof -i :8080 > /dev/null 2>&1; then
    echo "警告: 端口8080已被占用"
    echo "尝试停止旧服务..."
    lsof -t -i:8080 | xargs kill -9 2>/dev/null
    sleep 1
fi

# 启动后端服务（前台运行，便于观察日志）
python3 mock_backend.py
