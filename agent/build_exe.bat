@echo off
REM 终端安全监控Agent打包脚本 (Windows)
REM 用于将Python Agent打包为Windows可执行程序

echo ==========================================
echo   终端安全监控Agent - 打包脚本 (Windows)
echo ==========================================

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Python版本: %PYTHON_VERSION%

REM 检查是否存在虚拟环境
if exist "venv\Scripts\activate.bat" (
    echo 使用现有虚拟环境...
    call venv\Scripts\activate.bat
) else (
    echo 创建虚拟环境...
    python -m venv venv
    call venv\Scripts\activate.bat
)

REM 安装依赖
echo.
echo 安装依赖包...
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

REM 清理之前的构建
echo.
echo 清理之前的构建...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
del *.log 2>nul

REM 使用PyInstaller打包
echo.
echo 开始打包...
pyinstaller agent.spec --clean --noconfirm

REM 检查打包结果
if exist "dist\TerminalSecurityAgent.exe" (
    echo.
    echo ==========================================
    echo   打包成功！
    echo ==========================================
    echo 可执行文件位置: dist\TerminalSecurityAgent.exe
    echo.
    echo 使用说明：
    echo 1. 将dist文件夹中的所有内容复制到目标机器
    echo 2. 确保config文件夹在可执行文件同目录
    echo 3. 根据需要修改config\agent_config.json配置
    echo 4. 双击运行TerminalSecurityAgent.exe
    echo.
) else (
    echo.
    echo 打包失败，请查看日志
    pause
    exit /b 1
)

pause
