#!/bin/bash
# Agent生产环境启动脚本

# 配置文件路径
CONFIG_FILE="config/agent_config_production.json"

# 检查配置文件是否存在
if [ ! -f "$CONFIG_FILE" ]; then
    echo "错误: 配置文件不存在: $CONFIG_FILE"
    echo "请先配置 agent_config_production.json"
    exit 1
fi

# 读取agent_id
AGENT_ID=$(grep -o '"agent_id": *"[^"]*"' "$CONFIG_FILE" | cut -d'"' -f4)

echo "=========================================="
echo "终端安全监控Agent - 生产环境"
echo "=========================================="
echo "配置文件: $CONFIG_FILE"
echo "Agent ID: $AGENT_ID"
echo "服务器地址: $(grep -o '"server_url": *"[^"]*"' "$CONFIG_FILE" | cut -d'"' -f4)"
echo "=========================================="
echo ""
echo "正在启动Agent..."
echo ""

# 启动Agent（前台运行，便于观察日志）
python3 agent.py --config "$CONFIG_FILE"
