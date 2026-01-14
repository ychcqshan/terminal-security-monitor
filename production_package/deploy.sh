#!/bin/bash
# 生产环境一键部署脚本

set -e

echo "╔════════════════════════════════════════════════════════╗"
echo "║    终端安全监控系统 - 生产环境一键部署脚本              ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# 检查Python版本
echo "📋 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 未安装，请先安装 Python 3.8 或更高版本"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✅ Python 版本: $PYTHON_VERSION"

# 检查8080端口
echo ""
echo "📋 检查8080端口..."
if lsof -i :8080 > /dev/null 2>&1; then
    echo "⚠️  端口8080已被占用，正在尝试停止..."
    lsof -t -i:8080 | xargs kill -9 2>/dev/null || true
    sleep 1
    echo "✅ 端口8080已释放"
else
    echo "✅ 端口8080可用"
fi

# 检查必要文件
echo ""
echo "📋 检查必要文件..."
REQUIRED_FILES=("mock_backend.py" "start_backend.sh")
MISSING_FILES=()

for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        MISSING_FILES+=("$file")
    fi
done

if [ ${#MISSING_FILES[@]} -ne 0 ]; then
    echo "❌ 缺少必要文件: ${MISSING_FILES[*]}"
    echo "请确保在部署包目录中运行此脚本"
    exit 1
fi

echo "✅ 所有必要文件存在"

# 启动后端服务
echo ""
echo "🚀 启动Mock后端服务..."
nohup python3 mock_backend.py > backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > backend.pid
echo "✅ 后端服务已启动 (PID: $BACKEND_PID)"
echo "   服务地址: http://localhost:8080"

# 等待服务启动
echo ""
echo "⏳ 等待后端服务启动..."
sleep 3

# 测试服务
echo ""
echo "🧪 测试后端服务..."
if curl -s --max-time 5 http://localhost:8080/api/health > /dev/null 2>&1; then
    echo "✅ 后端服务运行正常"
    curl -s http://localhost:8080/api/health | python3 -m json.tool || true
else
    echo "❌ 后端服务启动失败"
    echo "查看日志: tail -20 backend.log"
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║                  部署成功！                              ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
echo "📊 服务信息:"
echo "  后端服务 PID: $BACKEND_PID"
echo "  后端服务地址: http://localhost:8080"
echo "  后端日志: backend.log"
echo ""
echo "📝 下一步操作:"
echo "  1. 查看后端日志: tail -f backend.log"
echo "  2. 测试API: curl http://localhost:8080/api/health"
echo "  3. 配置并启动Agent"
echo ""
echo "🛑 停止服务:"
echo "  kill \$(cat backend.pid)"
echo ""
