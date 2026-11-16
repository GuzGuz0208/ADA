@echo off
setlocal
cd /d "%~dp0"
title ADA-G2 - Interfaz

if exist ".venv\Scripts\python.exe" goto :tiene_venv

set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY (where python >nul 2>&1 && set "PY=python")
if not defined PY (
  echo No se encontro Python en este equipo.
  echo Instale Python 3.10 o superior desde https://www.python.org/downloads/
  echo y marque la casilla "Add python.exe to PATH". Luego vuelva a abrir este archivo.
  pause
  exit /b 1
)
echo Primera vez: creando el entorno .venv e instalando dependencias (puede tardar unos minutos)...
%PY% -m venv .venv
if errorlevel 1 goto :falla
".venv\Scripts\python.exe" -m pip install -r requirements.txt -r requirements-ui.txt
if errorlevel 1 goto :falla
".venv\Scripts\python.exe" -m pip install -e .
if errorlevel 1 goto :falla

:tiene_venv
echo Abriendo la interfaz en el navegador. Para cerrarla, cierre esta ventana.
".venv\Scripts\python.exe" -m streamlit run ui\app.py
if errorlevel 1 goto :falla
exit /b 0

:falla
echo.
echo Algo fallo (revise los mensajes de arriba). Si falta Streamlit, ejecute:
echo   .venv\Scripts\python.exe -m pip install -r requirements-ui.txt
pause
exit /b 1
