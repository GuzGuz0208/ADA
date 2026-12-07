@echo off
rem Uso:  preparacion_sustentacion\correr_caso.bat RUTA\AL\ARCHIVO.json
rem Prueba primero el formato de la segunda entrega (comando "segunda"); si el archivo no es de ese
rem formato (codigo 2), lo corre con el de la primera entrega (comando "run").
rem Las salidas quedan en results\sustentacion\  (enviar esa carpeta completa).
setlocal
cd /d "%~dp0\.."
if "%~1"=="" (
  echo Uso: preparacion_sustentacion\correr_caso.bat RUTA\AL\ARCHIVO.json
  exit /b 1
)
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -m ada_g2 segunda --input "%~1" --out results\sustentacion
if %errorlevel%==2 (
  echo.
  echo El archivo no tiene el formato de la segunda entrega. Probando con el de la primera entrega...
  "%PY%" -m ada_g2 run --input "%~1" --out results\sustentacion
)
echo.
echo Salida en results\sustentacion\
