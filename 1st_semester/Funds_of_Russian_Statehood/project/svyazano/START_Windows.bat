@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -B main.py
goto done
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python -B main.py
goto done
:missing
echo Please install Python 3.9 or later and run START_Windows.bat again.
pause
exit /b 1
:done
if errorlevel 1 pause
endlocal
