@echo off
REM Mock后端服务启动脚本（Windows）

ECHO ==========================================
ECHO 终端安全监控 - Mock后端服务
ECHO ==========================================
ECHO.
ECHO 正在启动后端服务...
ECHO 服务地址: http://localhost:8080
ECHO.

REM 检查8080端口是否被占用（Windows）
netstat -ano | findstr :8080 >nul
if %errorlevel% == 0 (
    ECHO 警告: 端口8080已被占用，请先停止占用该端口的程序
    ECHO 可以使用以下命令查看占用进程:
    ECHO   netstat -ano ^| findstr :8080
    ECHO.
    PAUSE
    EXIT /B 1
)

REM 启动后端服务
python mock_backend.py

PAUSE
