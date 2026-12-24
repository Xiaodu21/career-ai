@echo off
chcp 936 >nul
cd /d "%~dp0"
title 职航AI - 前端服务 端口5173

echo ========================================
echo   前端服务 Vue 3  -  端口 5173
echo ========================================
echo.

if exist "node_modules" goto deps_ok
echo 首次运行，正在安装前端依赖（请耐心等待）...
npm install --registry=https://registry.npmjs.org
if errorlevel 1 goto npm_fail
:deps_ok
echo 正在启动前端服务，请保持本窗口打开...
echo 访问地址: http://localhost:5173
echo.
npm run dev
echo.
echo 前端服务已停止。
pause
exit /b 0

:npm_fail
echo [错误] 前端依赖安装失败，请检查网络后重新运行。
echo.
pause
exit /b 1
