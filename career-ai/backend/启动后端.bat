@echo off
chcp 936 >nul
cd /d "%~dp0"
title 职航AI - 后端服务 端口8000

echo ========================================
echo   后端服务 FastAPI  -  端口 8000
echo ========================================
echo.

if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
echo 正在启动后端服务，请保持本窗口打开...
echo 接口文档: http://127.0.0.1:8000/docs
echo.
uvicorn app.main:app --reload --port 8000
echo.
echo 后端服务已停止。
pause
exit /b 0

:no_venv
echo [错误] 未找到虚拟环境 .venv
echo 请先回到工程根目录，运行「启动.bat」完成初始化。
echo.
pause
exit /b 1
