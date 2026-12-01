# Variante (c), relacion `competencia`: caso `entrada_G2_red_15_nodos`

- **Entrada:** `entrada_G2_red_15_nodos.json` (SHA-256 `d643788fd73415419baaa3b5c18694bd837d671630a0907ce1a483d64842b9ca`).
- **Parametros:** gamma=0.5, beneficiarios `S` (solo en la aditiva), modo `ambos`, politica `concentrado`, q=0.0, semilla 20261105.
- **Comando:** `python -m ada_g2 relacionados --input entrada_G2_red_15_nodos.json --out <carpeta_salida> --relacion competencia --gamma 0.5 --beneficiarios S --modo ambos --politica concentrado --q 0.0 --seed 20261105` (`--input` es la ruta al archivo).
- **Verificacion:** TODO CUMPLE (restricciones, certificados y referencia exacta si cabe).

| archivo | contenido |
|---|---|
| `resultado.json` | Por ronda: seleccion, topes, reparto, U, certificados, comparacion con el exacto, verificacion de restricciones y traza. Determinista salvo `entorno`. |
| `tiempo.csv` | Segundos por fase, UNA sola corrida sin calentamiento (no sirve para comparar tiempos); cambia en cada ejecucion. |
| `traza.md` | La traza en forma legible. Determinista. |

Modelo, algoritmos y garantias: informe, seccion `sec:vc`. La seleccion de cada ronda usa el mismo metodo que `run`; los topes restantes dependen del reparto de la variante.
