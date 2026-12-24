@echo off
chcp 936 >nul
cd /d "%~dp0"
title 职航AI - 一键启动

echo ========================================
echo   职航 AI - 一键启动（含环境诊断）
echo ========================================
echo.

echo [1/4] 检查 Python 环境...
where python >nul 2>&1
if errorlevel 1 goto no_python
python --version
echo.

echo [2/4] 检查 Node.js 环境...
where node >nul 2>&1
if errorlevel 1 goto no_node
node --version
echo.

echo [3/4] 准备后端环境（首次约需 1-2 分钟）...
cd /d "%~dp0backend"
if exist ".venv\Scripts\activate.bat" goto env_ready
echo   创建虚拟环境...
python -m venv .venv
if errorlevel 1 goto venv_fail
call .venv\Scripts\activate.bat
echo   安装后端依赖，请耐心等待...
pip install -r requirements.txt
if errorlevel 1 goto pip_fail
:env_ready
echo   后端环境就绪。
echo.

echo [4/4] 启动前后端服务...
start "CareerAI-Backend" cmd /k call "%~dp0backend\启动后端.bat"
start "CareerAI-Frontend" cmd /k call "%~dp0frontend\启动前端.bat"
timeout /t 3 >nul
start http://localhost:5173
echo.
echo 两个服务已在新窗口启动，浏览器将打开 http://localhost:5173
echo 本窗口可以关闭。若浏览器未自动打开，请手动访问该地址。
echo.
pause
exit /b 0

:no_python
echo.
echo   [错误] 没有找到 Python！
echo   请到 https://www.python.org/downloads/ 下载安装，
echo   安装第一屏务必勾选 "Add Python to PATH"，装完重新双击本文件。
goto fail

:no_node
echo.
echo   [错误] 没有找到 Node.js！
echo   请到 https://nodejs.org/ 下载 LTS 版本安装，装完重新双击本文件。
goto fail

:venv_fail
echo.
echo   [错误] 创建虚拟环境失败。
echo   请确认 Python 安装时勾选了 "Add Python to PATH"。
goto fail

:pip_fail
echo.
echo   [错误] 后端依赖安装失败，请检查网络连接后重试。
goto fail

:fail
echo.
echo ========================================
echo 启动失败。请按上面的提示处理后，重新双击本文件。
echo ========================================
pause
exit /b 1
