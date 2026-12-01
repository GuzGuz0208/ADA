# Interfaz gráfica de ADA-G2

**La interfaz no calcula nada por su cuenta.** Guarda el JSON cargado en una carpeta temporal, ejecuta el mismo
programa de la línea de comandos (`ada_g2 run`, en el mismo proceso) y muestra cuatro de los cinco archivos que ese
programa escribe: `resultado.json`, `tiempo.csv`, `traza.md` y `traza.csv`. El quinto, `LEEME.md` (descripción de la
carpeta del caso: fecha, versión, comando, protocolo de cronometraje), el CLI lo escribe pero la interfaz **no lo lee ni
lo muestra**. Por construcción, el resultado es idéntico al del CLI. Solo ejecuta `run`: las variantes (subcomando
`relacionados`) se usan desde la terminal.

## Instalar y abrir

- **Windows, doble clic:** `Iniciar_interfaz.bat` (en la raíz del repositorio). Si no existe `.venv`, lo crea e instala
  todo (necesita Python 3.10 o superior y conexión a internet la primera vez).
- **A mano:**
  ```
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ui.txt
  .venv\Scripts\python.exe -m pip install -e .
  .venv\Scripts\python.exe -m streamlit run ui/app.py
  ```
  (en Linux/macOS: `.venv/bin/python`). Ejecútelo desde la raíz del repositorio: allí está `.streamlit/config.toml`,
  que oculta el botón Deploy y el menú de desarrollador.

## Uso

Barra lateral: cargar el JSON (mismo esquema que `project-docs/entrada_G2_red_15_nodos.json`) o usar el caso de ejemplo;
opciones (modo, política de gasto, q, semilla, repeticiones; valores por defecto iguales a los del CLI); botón Ejecutar.

## Pestañas

- **Resumen:** TODO CUMPLE / FALLO, parámetros (N, T, k, B, L), totales, avisos y selección por ronda.
- **Por ronda** (Selección, Reparto, Verificación): heurística elegida, alternativas y pasos con ganancia marginal;
  unidades por nodo frente a su tope y traza unidad a unidad; tabla de restricciones (|S|<=k, suma c<=L, suma x<=B,
  x_i<=tope...), certificados y comparación con el exacto cuando existe.
- **Traza completa:** el `traza.md`.
- **Tiempos:** el `tiempo.csv`.
- **Descargas:** los cuatro archivos de datos (`resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv`); no incluye `LEEME.md`.

Entrada inválida (código 2): se muestra la lista de errores tal como la emite el programa. Código 3: falla una
restricción o certificado. Las tablas largas tienen desplazamiento; no se asume ningún número de nodos ni de rondas.

## Pruebas

`pytest -q tests/test_ui.py` (se omite solo si Streamlit no está instalado).
