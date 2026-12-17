@echo off
setlocal
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto comprobar
py -3.12 -V >nul 2>nul
if not errorlevel 1 (
    py -3.12 -m venv .venv
    goto comprobar
)
py -3.11 -V >nul 2>nul
if not errorlevel 1 (
    py -3.11 -m venv .venv
    goto comprobar
)
python -c "import sys; assert sys.version_info[:2] in [(3,11),(3,12)]" >nul 2>nul
if errorlevel 1 goto python_error
python -m venv .venv
:comprobar
if not exist .venv\Scripts\python.exe goto python_error
rem Si ya se instalaron las dependencias, abrir sin consultar Internet.
.venv\Scripts\python.exe -c "import streamlit, commalaga, geopandas, sklearn, duckdb" >nul 2>nul
if not errorlevel 1 goto abrir
.venv\Scripts\python.exe -m pip install -e .
if errorlevel 1 goto instalar_error
:abrir
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
goto fin
:python_error
echo Instala Python 3.11 o 3.12 de 64 bits. Consulta docs\instalacion.md.
pause
goto fin
:instalar_error
echo No se pudo instalar. Comprueba Internet y docs\instalacion.md.
pause
:fin
endlocal
