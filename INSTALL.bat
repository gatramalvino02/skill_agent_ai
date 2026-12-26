@echo off
setlocal
cd /d "%~dp0"

set "NO_PAUSE="
if /i "%~1"=="--no-pause" set "NO_PAUSE=1"

set "PY_CMD="
where python >nul 2>&1
if %errorlevel%==0 (
    set "PY_CMD=python"
) else (
    where py >nul 2>&1
    if %errorlevel%==0 set "PY_CMD=py -3"
)

if "%PY_CMD%"=="" (
    echo [ERROR] Python 3.8+ tidak ditemukan. Install dari https://python.org dan centang "Add Python to PATH".
    if "%NO_PAUSE%"=="" pause
    exit /b 1
)

echo === Installing Skill Agent (Unified + Global ALWAYS-ON) ===
%PY_CMD% "%~dp0scripts\install_universal.py" --global --doctor
if errorlevel 1 (
    echo [ERROR] Instalasi gagal.
    if "%NO_PAUSE%"=="" pause
    exit /b 1
)

if exist "%USERPROFILE%\.skill-agent\scripts\unified_engine.py" (
    echo === Verifying installed Unified Hub ===
    %PY_CMD% "%USERPROFILE%\.skill-agent\scripts\unified_engine.py" check-repo --cwd "%USERPROFILE%\.skill-agent"
    if errorlevel 1 (
        echo [ERROR] Verifikasi hub gagal.
        if "%NO_PAUSE%"=="" pause
        exit /b 1
    )
)

echo.
echo [SELESAI] Semua komponen Skill Agent sudah terinstal! Buka chat baru di AI app kamu.
if "%NO_PAUSE%"=="" pause
exit /b 0
