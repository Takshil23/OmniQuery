@echo off
echo Starting OmniQuery backend with Python 3.10...

REM Determine the project root path
for %%I in ("%~dp0.") do set "PROJECT_ROOT=%%~fI"

REM Set the backend path
set "BACKEND_PATH=%PROJECT_ROOT%\backend"

REM Check if venv_310 exists in current directory or backend directory
if exist "%PROJECT_ROOT%\venv_310\Scripts\activate.bat" (
    call "%PROJECT_ROOT%\venv_310\Scripts\activate.bat"
) else if exist "%BACKEND_PATH%\venv_310\Scripts\activate.bat" (
    call "%BACKEND_PATH%\venv_310\Scripts\activate.bat"
) else (
    echo Error: Virtual environment not found!
    echo Expected at: "%BACKEND_PATH%\venv_310" or "%PROJECT_ROOT%\venv_310"
    pause
    exit /b 1
)

REM Change to the backend directory if it exists
if exist "%BACKEND_PATH%" (
    cd /d "%BACKEND_PATH%"
) else (
    echo Error: Backend directory not found at "%BACKEND_PATH%"
    pause
    exit /b 1
)

echo Starting uvicorn server...
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause 