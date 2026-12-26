@echo off
chcp 936 >nul
cd /d "%~dp0"
title ְ��AI - ��˷��� �˿�8000

echo ========================================
echo   ��˷��� FastAPI  -  �˿� 8000
echo ========================================
echo.

if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
echo ����������˷����뱣�ֱ����ڴ�...
echo �ӿ��ĵ�: http://127.0.0.1:8000/docs
echo.
uvicorn app.main:app --host 0.0.0.0 --reload --port 8000
echo.
echo ��˷�����ֹͣ��
pause
exit /b 0

:no_venv
echo [����] δ�ҵ����⻷�� .venv
echo ���Ȼص����̸�Ŀ¼�����С�����.bat����ɳ�ʼ����
echo.
pause
exit /b 1

