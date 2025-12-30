@echo off
echo Setting up Python 3.10 virtual environment...

REM Determine the project root path
for %%I in ("%~dp0.") do set "PROJECT_ROOT=%%~fI"

REM Set the backend path
set "BACKEND_PATH=%PROJECT_ROOT%\backend"

REM Check if backend directory exists
if not exist "%BACKEND_PATH%" (
    echo Error: Backend directory not found at "%BACKEND_PATH%"
    pause
    exit /b 1
)

REM Navigate to backend directory
cd /d "%BACKEND_PATH%"

REM Create virtual environment if it doesn't exist
if not exist "venv_310" (
    echo Creating new virtual environment...
    python -m venv venv_310
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment
call venv_310\Scripts\activate.bat

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt

echo.
echo Setup completed successfully!
echo You can now run run_backend.bat to start the application.
pause 