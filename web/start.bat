@echo off
REM Web前端启动脚本（Windows）

ECHO ╔════════════════════════════════════════════════════════╗
ECHO ║    终端安全监控系统 - Web管理界面                        ║
ECHO ╚════════════════════════════════════════════════════════╝
ECHO.
ECHO 正在启动开发服务器...
ECHO.

REM 检查是否已安装依赖
IF NOT EXIST "node_modules" (
    ECHO 首次运行，正在安装依赖...
    CALL npm install
)

REM 启动开发服务器
CALL npm run dev

PAUSE
