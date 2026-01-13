@echo off
REM Agent生产环境启动脚本（Windows）

SET CONFIG_FILE=config\agent_config_production.json

REM 检查配置文件是否存在
IF NOT EXIST "%CONFIG_FILE%" (
    echo 错误: 配置文件不存在: %CONFIG_FILE%
    echo 请先配置 agent_config_production.json
    PAUSE
    EXIT /B 1
)

ECHO ==========================================
ECHO 终端安全监控Agent - 生产环境
ECHO ==========================================
ECHO 配置文件: %CONFIG_FILE%
ECHO ==========================================
ECHO.
ECHO 正在启动Agent...
ECHO.

REM 启动Agent
python agent.py --config %CONFIG_FILE%

PAUSE
