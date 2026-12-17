@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo Abre ABRIR-WINDOWS.bat antes de ejecutar las pruebas.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m pip install -e ".[dev]"
if errorlevel 1 exit /b 1
set OMP_NUM_THREADS=2
set OPENBLAS_NUM_THREADS=2
set LOKY_MAX_CPU_COUNT=2
.venv\Scripts\python.exe -m pytest --cov=commalaga --cov-report=term-missing
pause
endlocal
