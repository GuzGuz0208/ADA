@echo off
rem Corre TODOS los casos (datos de la profesora, control de la guia y caso base) y las pruebas.
rem Sirve para comprobar en el PC de la sustentacion que todo funciona antes de empezar.
setlocal
cd /d "%~dp0\.."
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
for %%f in (data-segunda-entrega\g2\variante_1.json data-segunda-entrega\g2\variante_2.json data-segunda-entrega\g2\variante_3.json casos_control\g2_control_competencia.json) do (
  echo ================ %%f
  "%PY%" -m ada_g2 segunda --input %%f --out results\verificacion
)
echo ================ caso base de la primera entrega
"%PY%" -m ada_g2 run --input project-docs\entrada_G2_red_15_nodos.json --out results\verificacion
echo ================ pruebas
"%PY%" -m pytest -q
pause
