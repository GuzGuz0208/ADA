"""Arnes de validacion experimental (T13). Ver README.md.

IMPORTANTE: fija los hilos de BLAS/OpenMP ANTES de que se importe numpy (D-11, reproducibilidad).
Por defecto 1 hilo; se puede cambiar con la variable de entorno ADA_EXP_HILOS (antes de lanzar Python).
Si numpy ya estaba importado (p. ej. bajo pytest) esto no tiene efecto y el arnes lo registra en los metadatos.
"""
import os
import sys

NUMPY_PREIMPORTADO = "numpy" in sys.modules

_H = os.environ.get("ADA_EXP_HILOS", "1")
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = _H
