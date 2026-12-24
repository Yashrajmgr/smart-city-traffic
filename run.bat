@echo off
REM Starts the Smart City Traffic Management System on http://127.0.0.1:5000
REM Uses a Python installation that has Flask (tries "py -3.10", then "py", then "python").
cd /d "%~dp0"

py -3.10 -c "import flask" >nul 2>&1
if %errorlevel%==0 (
    py -3.10 app.py
    goto end
)

py -c "import flask" >nul 2>&1
if %errorlevel%==0 (
    py app.py
    goto end
)

python -c "import flask" >nul 2>&1
if %errorlevel%==0 (
    python app.py
    goto end
)

echo Flask was not found. Install it first, for example:
echo     py -m pip install -r requirements.txt
echo Then run this file again.

:end
pause
