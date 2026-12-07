# Guía de la interfaz (Streamlit)

## Qué es

Una página web local que **ejecuta el mismo programa** (`ada_g2`) y muestra sus archivos de salida. **No calcula nada por su cuenta:** todo número que aparece sale de `resultado.json`, `traza.md`, `tiempo.csv` y `log.txt`. Es opcional: la entrega no depende de ella.

## Cómo abrirla

- Doble clic en `Iniciar_interfaz.bat` (en la raíz del proyecto). La primera vez crea el entorno e instala las dependencias.
- O desde la terminal: `.venv\Scripts\python.exe -m streamlit run ui\app.py`
- Se abre en el navegador (normalmente http://localhost:8501). Para cerrarla, cerrar la ventana negra.

## Cómo se usa

**Barra lateral:**
1. **Archivo JSON:** arrastrar el archivo y pulsar **Ejecutar el archivo cargado**. **La interfaz detecta el formato sola:** si el archivo trae `cubre`, una tabla `utilidad` o los bloques `aditivo`/`competencia`, usa el comando `segunda`; si no, usa `run` (primera entrega).
2. **Usar el caso de ejemplo (15 nodos):** corre el caso de la primera entrega.
3. **Segunda entrega:** una lista con `variante_1.json`, `variante_2.json`, `variante_3.json` y `g2_control_competencia.json`. Se elige uno y se pulsa **Ejecutar este caso de la segunda entrega**.
4. **Opciones:** modo, política y q son **solo de la primera entrega**. La semilla y las repeticiones valen para las dos.

**Pestañas, primera entrega:** Resumen (parámetros, Σf, Σu, selección por ronda, gasto por nodo) · Por ronda (Selección, Reparto, Verificación) · Traza completa · Tiempos · Descargas.

**Pestañas, segunda entrega:**
- **Resumen:** un bloque por variante, con una explicación en lenguaje claro, la tabla de resultados y las comprobaciones (sí/no):
  - V1: voraz por razón, mejor individual, salida y óptimo por fuerza bruta.
  - V2: utilidad total de cada política, la mejor, y una tabla por ronda (fallan, elegidos, cupo, gastado, lo que pasa a la siguiente, reparto, utilidad).
  - Aditivo: utilidad del voraz frente al óptimo por programación dinámica; unidades y grado de cada nodo.
  - Competencia: voraz real, heurística H y óptimo; si el voraz y H son óptimos.
- **Log:** lo mismo que imprime la consola.
- **Traza:** cada elección paso a paso.
- **Tiempos:** mediana por fase.
- **Descargas:** `log.txt`, `resultado.json`, `traza.md` y `tiempo.csv`.

Mensajes: verde "TODO CUMPLE"; rojo "FALLO" (alguna comprobación no se cumple) o "Entrada inválida" (con el mensaje del programa que dice qué campo falta).

## Estado comprobado (6 dic)

| Comprobación | Resultado |
|---|---|
| `tests/test_ui.py` (primera entrega, sin navegador y con AppTest) | pasa |
| `tests/test_ui_segunda.py` (detección del formato, envoltura igual al CLI, entrada inválida, AppTest con variante_2 → "TODO CUMPLE" y métrica 344) | pasa (4 pruebas) |
| Navegador real (Playwright): botón "Ejecutar este caso de la segunda entrega" con variante_1 | muestra "TODO CUMPLE" y el bloque "Variante 1: costos" |
| Carga con el botón de subir archivo | AppTest no puede simularla; usa el mismo código que los botones. **Pruébala tú una vez** arrastrando `data-segunda-entrega\g2\variante_3.json` |

## Archivos

| Archivo | Qué hace |
|---|---|
| `ui/app.py` | la página: barra lateral, pestañas, `resultados_segunda` (vista de la segunda entrega) |
| `ui/envoltura.py` | corre `ada_g2 run` en una carpeta temporal y lee sus archivos |
| `ui/envoltura_segunda.py` | `es_formato_segunda` (detecta el formato) y `ejecutar_segunda` (corre `ada_g2 segunda` y lee sus cuatro archivos) |
| `Iniciar_interfaz.bat` | crea el entorno si no existe y abre la página |
