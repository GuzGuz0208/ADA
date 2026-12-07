# Carpeta de preparación — sustentación del 7 de diciembre (8 a. m.)

## Orden de lectura esta noche

| # | Archivo | Para qué | Tiempo |
|---|---|---|---|
| 1 | [01_que_cambio_entre_entregas.md](01_que_cambio_entre_entregas.md) | entender por qué hay un módulo nuevo | 5 min |
| 2 | [../guia/GUIA_SUSTENTACION_SEGUNDA.md](../guia/GUIA_SUSTENTACION_SEGUNDA.md) | **guía de estudio de la segunda entrega**: las tres variantes en llano, T(n), garantías, cifras, preguntas | 40 min |
| 3 | [02_guia_de_cambios.md](02_guia_de_cambios.md) | **qué editar si piden un cambio** (sin IA), con cambios ensayados | 30 min |
| 4 | [03_guia_interfaz.md](03_guia_interfaz.md) | cómo funciona la interfaz y cómo comprobarla | 10 min |
| 5 | [04_cumplimiento.md](04_cumplimiento.md) | lista de cumplimiento de las dos guías | 5 min |
| 6 | [../guia/GUIA_ESTUDIO.md](../guia/GUIA_ESTUDIO.md) | guía de la primera entrega (el problema base, NP-dureza, 1 − 1/e) | repaso |

## Mañana, en orden

1. Abrir PowerShell en la carpeta del proyecto.
2. Comprobar que todo corre: doble clic en `preparacion_sustentacion\correr_todo.bat`. Debe decir "TODO CUMPLE" cinco veces y luego "… passed".
3. **Etapa grupal:** cuando den el archivo:
   ```
   preparacion_sustentacion\correr_caso.bat RUTA\DEL\ARCHIVO.json
   ```
   El script detecta el formato solo: prueba el de la segunda entrega y, si no lo es, usa el de la primera. Hay que enviar la carpeta que aparece en `results\sustentacion\`, en especial `log.txt` y `resultado.json`.
   Si prefieren verlo en pantalla: doble clic en `Iniciar_interfaz.bat` y cargar el archivo (ver la guía de la interfaz).
4. **Etapa individual:** buscar el cambio en [02_guia_de_cambios.md](02_guia_de_cambios.md). Editar, volver a correr el caso y mostrar el log.

## Estado verificado (6 dic, noche)

- Los cuatro casos de la segunda entrega y el caso base dan **TODO CUMPLE**.
- Pruebas: 740 en total más 4 nuevas de la interfaz. Todas pasan (`.venv\Scripts\python.exe -m pytest -q`).
- Interfaz: probada en el navegador con los datos de la segunda entrega.
- Pendiente tuyo: **recompilar en letX** `informe/main.tex` (con la sección 9 nueva) y `manual/manual_tecnico.tex`. Pedirme el push cuando quieras subir.
