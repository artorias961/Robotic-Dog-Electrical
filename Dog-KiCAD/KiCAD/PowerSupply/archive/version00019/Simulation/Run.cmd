@echo off
setlocal
set "PY=%USERPROFILE%\AppData\Local\KiCad\10.0\python-environments\com.github.drewsum.kipi\Scripts\python.exe"
if not exist "%PY%" (echo KiPI environment missing. See README.md & pause & exit /b 1)
"%PY%" "%~dp0Run.py"
if errorlevel 1 echo Run stopped. Check Results and error above.
pause
