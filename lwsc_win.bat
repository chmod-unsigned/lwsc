@echo off

CHCP 65001 > nul
echo ==================
echo = Launching LWSC =
echo ==================

if not exist "env\" (
    echo [INFO] venv not found. Creating one...
    python -m venv env
    if errorlevel 1 (
        echo [KO] Python is not installed or not in windows PATH.
        goto error
    )
    echo [OK] venv created.

    echo [INFO] Installing requirements from requirements.txt...
    ".\env\Scripts\pip.exe" install --upgrade pip
    ".\env\Scripts\pip.exe" install -r requirements.txt
    echo [OK] Rquirements installed.
)

echo [INFO] Starting LWSC...
".\env\Scripts\python3.exe" lwsc.py
goto end

:error
echo [OK] Script could not launch.

:end
echo [INFO] End of execution.
pause