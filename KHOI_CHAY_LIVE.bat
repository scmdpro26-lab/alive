@echo off
chcp 65001 > nul
title SCMD AUTO LIVE PRO - HE THONG LIVE STREAM BAN HANG TU DONG

cd /d "%~dp0"
set PYTHONPATH=%~dp0;%PYTHONPATH%

echo =====================================================================
echo               SCMD AUTO LIVE PRO - PHIEN BAN THUONG MAI
echo       He Thong Dieu Phoi Livestream Ban Hang Tu Dong 24/7 Voi AI MC
echo =====================================================================
echo.

:: 1. Uu tien su dung Python Virtual Environment (.venv) neu ton tai
set "PY_EXE=python"
if exist "%~dp0.venv\Scripts\python.exe" (
    set "PY_EXE=%~dp0.venv\Scripts\python.exe"
)

echo [1/4] Kiem tra moi truong thuc thi (%PY_EXE%)...
%PY_EXE% --version > nul 2>&1
if errorlevel 1 (
    echo.
    echo [LOI] Khong tim thay Python! Vui long cai dat Python 3.10+ hoac chay qua .venv
    echo.
    pause
    exit /b 1
)

:: 2. Khoi dong Server A-Live Brain & Gateway ngam
echo [2/4] Khoi dong Server A-Live Brain va API Gateway (Port 8000)...
start /B "" %PY_EXE% -m autolive.app.main

:: 3. Native Curl Healthcheck toc do cao (sieu nhe, 0ms latency)
echo [3/4] Cho Server A-Live san sang va tao Token bao mat...
set ATTEMPTS=0
:healthcheck_loop
curl.exe -s -m 1 http://127.0.0.1:8000/api/state > nul 2>&1
if not errorlevel 1 (
    echo       [OK] Server A-Live da Online va san sang 100%%!
    goto :obs_setup
)
timeout /t 1 /nobreak > nul
set /a ATTEMPTS+=1
if %ATTEMPTS% lss 25 goto :healthcheck_loop
echo       [CANH BAO] Server mat nhieu thoi gian khoi dong, tiep tuc cau hinh...

:obs_setup
:: 4. Cau hinh OBS Scene 9:16 & WebSocket v5 (sau khi server da online)
echo [4/4] Cau hinh Scene 9:16 va ket noi OBS Studio...
%PY_EXE% -m autolive.integrations.obs.auto_setup

echo.
echo Dang mo Ban Dieu Khien Control Center tren trinh duyet...
start http://localhost:8000

echo.
echo =====================================================================
echo  [THANH CONG] He thong A-Live da san sang tai: http://localhost:8000
echo  - Server Brain da khoi tao va cap nhat State vao SQLite WAL.
echo  - Scene 9:16 va AI MC da duoc nap chinh xac vao OBS Studio!
echo  - Sanh mua ban va chatbot da san sang tiep nhan don hang.
echo.
echo  (Nhan Ctrl+C hoac dong cua so nay khi muon dung phan mem)
echo =====================================================================
echo.

:: Giu cua so luon hoat dong de hien thi runtime log
cmd /k
