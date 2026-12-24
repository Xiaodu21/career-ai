#!/bin/bash
# 职航 AI 一键启动（macOS / Linux）
cd "$(dirname "$0")"

echo "========================================"
echo "  职航 AI - 一键启动"
echo "========================================"
echo ""

echo "[1/3] 准备后端环境..."
cd backend
if [ ! -d .venv ]; then python3 -m venv .venv; fi
source .venv/bin/activate
pip3 install -r requirements.txt -q
cd ..

echo "[2/3] 准备前端环境..."
cd frontend
if [ ! -d node_modules ]; then npm install --registry=https://registry.npmjs.org; fi
cd ..

echo "[3/3] 启动服务..."
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ../frontend

cleanup() {
  kill "$BACKEND_PID" 2>/dev/null
  echo ""
  echo "服务已停止。"
}
trap cleanup EXIT

echo ""
echo "----------------------------------------"
echo " 后端接口文档: http://127.0.0.1:8000/docs"
echo " 前端访问地址: http://localhost:5173"
echo " 停止服务: 按 Ctrl+C"
echo "----------------------------------------"
echo ""

npm run dev
