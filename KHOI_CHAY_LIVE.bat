@echo off
chcp 65001 > nul
title SCMD AUTO LIVE PRO - HE THONG LIVE STREAM BAN HANG TU DONG

echo =====================================================================
echo               SCMD AUTO LIVE PRO - PHIEN BAN THUONG MAI
echo       He Thong Dieu Phoi Livestream Ban Hang Tu Dong 24/7 Voi AI MC
echo =====================================================================
echo.
echo [1/4] Dang kiem tra moi truong he thong...

python --version > nul 2>&1
if %errorlevel% neq 0 (
    echo [LOI] May tinh cua ban chua cai dat Python!
    echo Vui long cai dat Python 3.11 hoac 3.12 de su dung.
    pause
    exit /b
)

echo [2/4] Dang khoi dong Bo Dieu Khien Live Brain va Virtual MC...
start /B python -m autolive.app.main

echo [3/4] Dang tu dong cau hinh Scene 9:16 va khoi dong OBS Studio...
python -m autolive.integrations.obs.auto_setup
if exist "D:\obs-studio\bin\64bit\obs64.exe" (
    start "" /D "D:\obs-studio\bin\64bit" "D:\obs-studio\bin\64bit\obs64.exe" --collection "SCMD_Auto_Live"
) else if exist "C:\Program Files\obs-studio\bin\64bit\obs64.exe" (
    start "" /D "C:\Program Files\obs-studio\bin\64bit" "C:\Program Files\obs-studio\bin\64bit\obs64.exe" --collection "SCMD_Auto_Live"
) else if exist "%USERPROFILE%\Desktop\123\OBS Studio.lnk" (
    start "" "%USERPROFILE%\Desktop\123\OBS Studio.lnk"
)

echo [4/4] Dang mo Giao Dien Dieu Khien Control Center...
timeout /t 2 /nobreak > nul
start http://localhost:8000

echo.
echo =====================================================================
echo  [THANH CONG] He thong da san sang tai: http://localhost:8000
echo  - OBS Studio da duoc tu dong nap san Scene 9:16 va MC AI!
echo  - Ban co the phat song ngay ma khong can thao tac thu cong nao.
echo.
echo  (Dong cua so nay khi muon tat phan mem)
echo =====================================================================
echo.

:: Keep window alive
cmd /k
