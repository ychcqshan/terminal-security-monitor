#!/bin/bash
# 终端安全监控Agent打包脚本
# 用于将Python Agent打包为Windows可执行程序

set -e

echo "=========================================="
echo "  终端安全监控Agent - 打包脚本"
echo "=========================================="

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $PYTHON_VERSION"

# 检查是否存在虚拟环境
if [ -d "venv" ]; then
    echo "使用现有虚拟环境..."
    source venv/bin/activate
else
    echo "创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
fi

# 安装依赖
echo ""
echo "安装依赖包..."
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

# 清理之前的构建
echo ""
echo "清理之前的构建..."
rm -rf build dist *.log

# 使用PyInstaller打包
echo ""
echo "开始打包..."
pyinstaller agent.spec --clean --noconfirm

# 检查打包结果
if [ -f "dist/TerminalSecurityAgent.exe" ]; then
    echo ""
    echo "=========================================="
    echo "  打包成功！"
    echo "=========================================="
    echo "可执行文件位置: dist/TerminalSecurityAgent.exe"
    echo ""
    echo "使用说明："
    echo "1. 将dist文件夹中的所有内容复制到目标机器"
    echo "2. 确保config文件夹在可执行文件同目录"
    echo "3. 根据需要修改config/agent_config.json配置"
    echo "4. 双击运行TerminalSecurityAgent.exe"
    echo ""
else
    echo ""
    echo "打包失败，请查看日志"
    exit 1
fi
