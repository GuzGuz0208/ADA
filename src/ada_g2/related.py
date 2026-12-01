"""Variante (c), nodos relacionados (informe, Seccion sec:vc, 08_variante_relacionados.tex).

Dos modelos sobre el grafo G del JSON (vecinos: i != j con w_ij > 0; VC-1), dentro de cada ronda:

- aditiva:     U^ad(x) = sum_{i en W} [u_i(x_i) + gamma sum_{j en N(i)} ln(1+x_j)]   (vc:eq-ad), exacta con el voraz
  de la Parte 1 sobre a~_j = a_j + gamma d_W(j) (vc:cor-ln, Algoritmo vc:alg-aditivo).
- competencia: U^co(x) = sum_{i en S} u_i(x_i) (1 - (gamma/B) sum_{j en N_S(i)} x_j)  (vc:eq-co), NP-dificil
  (vc:prop-np); heuristica H (Algoritmo vc:alg-heur) con garantia rho = 1 - gamma (B-1)/B (vc:teo-heur).

La seleccion (Parte 2) no cambia (vc:obs-p2): solo se sustituye el reparto y, por tanto, los topes restantes.
Las referencias exactas (solo para comparar) estan en ``related_exact``; la escritura, en ``related_trace``.
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field

import numpy as np

from . import certificates as cert
from . import rounds
from .allocate import ResultadoReparto, asignar
from .io import Instancia
from .model import f_directa, ganancia_marginal, utilidad
from .select import MODOS, ResultadoSeleccion, limites, seleccionar

TOL = 1e-9              # tolerancia de los certificados
EPS_MEJORA = 1e-12      # epsilon de la busqueda local (VC-6)
RELACIONES = ("aditiva", "competencia")
BENEFICIARIOS = ("S", "V")
GAMMA_POR_DEFECTO = 0.5  # VC-4


# ---------------------------------------------------------------- grafo

def aristas(inst: Instancia) -> list:
    """Lista [(u, v, w)] con u < v y w > 0, en orden lexicografico (VC-1).

    Pre: inst.W simetrica. Pos: cada arista de peso positivo exactamente una vez, sin la diagonal (no hay lazos).
    T(N) = Theta(N^2): ``io.Instancia`` conserva W y no la lista del JSON; se hace una sola vez por ejecucion.
    """
    n = inst.N
    W = inst.W
    return [(u, v, float(W[u, v])) for u in range(n) for v in range(u + 1, n) if W[u, v] > 0]


def grados(N: int, aris: list, en_S: list, en_W: list) -> list:
    """d_W(j) = |N(j) inter W| para j en S (lineas 1-7 del Algoritmo vc:alg-aditivo).

    Pre: aristas sin lazos ni repeticiones; en_S y en_W booleanos de longitud N. Pos: d[j] = d_W(j) si j en S y 0 si
    no. Invariante: antes de la arista e, d[j] cuenta las aristas e' < e con w > 0 que unen j con un nodo de W.
    T(N, m) = Theta(N + m).
    """
    d = [0] * N
    for u, v, w in aris:
        if w > 0 and en_W[u] and en_S[v]:
            d[v] += 1
        if w > 0 and en_W[v] and en_S[u]:
            d[u] += 1
    return d


def subgrafo(N: int, aris: list, S: list) -> tuple:
    """(Ady, Mady) de G[S] con indices locales 0..n-1 segun el orden de S (linea 1 del Algoritmo vc:alg-heur).

    Pre: S sin repetidos, indices en [0, N); aristas sin lazos. Pos: Ady simetrica, Mady su matriz booleana.
    T = Theta(N + m + n^2).
    """
    n = len(S)
    loc = [-1] * N
    for p, i in enumerate(S):
        loc[i] = p
    ady: list = [[] for _ in range(n)]
    mady = [[False] * n for _ in range(n)]
    for u, v, w in aris:
        p, q = loc[u], loc[v]
        if w > 0 and p >= 0 and q >= 0:
            ady[p].append(q)
            ady[q].append(p)
            mady[p][q] = mady[q][p] = True
    return ady, mady


# ---------------------------------------------------------------- caso aditivo

@dataclass
class ResultadoAditivo:
    """Salida de ``reparto_aditivo`` (listas alineadas con S)."""

    d: list                      # d_W(j)
    a_mod: list                  # a~_j = a_j + gamma d_W(j)
    reparto: ResultadoReparto    # de asignar(a~, topes, B)
    u_agrupada: float            # sum_j u_j(x_j) + gamma d_W(j) ln(1+x_j)   (vc:lem-agrupar)
    u_directa: float             # vc:eq-ad sin agrupar


def utilidad_aditiva_agrupada(a: list, d: list, gamma: float, x: list) -> float:
    """sum_{j en S} [u_j(x_j) + gamma d_W(j) ln(1+x_j)] (vc:teo-aditivo(a)). Listas alineadas con S. T = Theta(n)."""
    return float(sum(utilidad(a[p], x[p]) + gamma * d[p] * math.log1p(x[p]) for p in range(len(x))))


def utilidad_aditiva_directa(a: list, W_set: list, vecinos: list, gamma: float, x: list) -> float:
    """U^ad_W(x) por la definicion vc:eq-ad, SIN agrupar (para verificar la agrupacion).

    Pre: a y x de longitud N (x_j = 0 fuera de S); vecinos[i] = N(i); W_set lista de nodos que se cuentan.
    T = Theta(|W| + sum_{i en W} d(i)) = O(N + m).
    """
    return float(sum(utilidad(a[i], x[i]) + gamma * sum(math.log1p(x[j]) for j in vecinos[i]) for i in W_set))


def reparto_aditivo(inst: Instancia, aris: list, S: list, topes: list, gamma: float, W_set: list) -> ResultadoAditivo:
    """Algoritmo vc:alg-aditivo (RepartoAditivo) con h(x) = ln(1+x).

    Pre: S creciente y contenido en W_set; topes de longitud N, enteros >= 0; gamma >= 0; grafo sin lazos (S puede
    ser vacio: reparto vacio). Pos: x factible y U^ad_W(x) maxima (vc:teo-aditivo, vc:cor-ln).
    T(N, m, n, B) = Theta(N + m) + O(n + B (1 + log n)), incluida la evaluacion sin agrupar, O(N + m).
    """
    en_S, en_W = [False] * inst.N, [False] * inst.N
    for i in S:
        en_S[i] = True
    for i in W_set:
        en_W[i] = True
    d_todos = grados(inst.N, aris, en_S, en_W)
    a = [float(inst.a[i]) for i in S]
    d = [d_todos[i] for i in S]
    a_mod = [a[p] + gamma * d[p] for p in range(len(S))]
    rep = asignar(a_mod, [topes[i] for i in S], inst.B)
    vecinos: list = [[] for _ in range(inst.N)]
    for u, v, _ in aris:
        vecinos[u].append(v)
        vecinos[v].append(u)
    x_todos = [0] * inst.N
    for p, i in enumerate(S):
        x_todos[i] = rep.x[p]
    directa = utilidad_aditiva_directa([float(v) for v in inst.a], W_set, vecinos, gamma, x_todos)
    return ResultadoAditivo(d, a_mod, rep, utilidad_aditiva_agrupada(a, d, gamma, rep.x), directa)


def certificar_aditivo(res: ResultadoAditivo, topes: list, B: int) -> dict:
    """Certificado del caso aditivo: dualidad con a~ (prop:dualidad via vc:cor-ln) y agrupada = sin agrupar.

    Pre: topes alineados con S. Pos: dict JSON-able con ok. Tolerancia relativa 1e-9. T = O(n).
    """
    dual = cert.certificar_reparto(res.a_mod, topes, B, res.reparto)
    tol = TOL * max(1.0, abs(res.u_agrupada))
    dif = abs(res.u_agrupada - res.u_directa)
    dif_mod = abs(res.u_agrupada - res.reparto.utilidad)
    return {"dualidad": dual, "dif_agrupada_directa": dif, "dif_agrupada_a_modificado": dif_mod, "tolerancia": TOL,
            "ok": bool(dual["ok"] and dif <= tol and dif_mod <= tol)}


# ---------------------------------------------------------------- competencia: funcion objetivo y cota

def utilidad_competencia(a: list, x: list, B: int, gamma: float, ady: list) -> float:
    """U^co(x) (vc:eq-co) evaluada directamente. Pre: B >= 0 (B = 0 => x = 0 => 0). T = Theta(n + m_S).

    No exige gamma <= 1 (con gamma > 1 un sumando puede ser negativo, vc:prop-factor).
    """
    if B == 0:
        return 0.0
    c = gamma / B
    return float(sum(utilidad(a[i], x[i]) * (1.0 - c * sum(x[j] for j in ady[i])) for i in range(len(a))))


def rho_garantia(gamma: float, B: int) -> float | None:
    """rho = 1 - gamma (B-1)/B (vc:prop-cota); None si B = 0 (no hay nada que repartir, VC-5). T = O(1)."""
    return None if B == 0 else 1.0 - gamma * (B - 1) / B


# ---------------------------------------------------------------- competencia: monticulo indexado y voraz real

class MonticuloIndexado:
    """Monticulo binario de maximos con posiciones (orden: mayor clave; en empate, menor indice, D-12).

    Invariante: pos[i] = 0 si i no esta; si esta, _h[pos[i]-1] = i, y ningun hijo precede a su padre en el orden.
    maximo: O(1). extraer_max y cambiar_clave: O(1 + log n). Construccion: O(n').
    """

    def __init__(self, pares: list, n: int) -> None:
        """Pre: pares [(clave, i)] con i distintos en [0, n). Pos: monticulo valido. T = O(n + n')."""
        self.clave = [0.0] * n
        self.pos = [0] * n
        self._h: list = []
        for k, i in pares:
            self.clave[i] = k
            self._h.append(i)
            self.pos[i] = len(self._h)
        for t in range(len(self._h) // 2 - 1, -1, -1):
            self._bajar(t)

    def __len__(self) -> int:
        return len(self._h)

    def _precede(self, i: int, j: int) -> bool:
        """True si i va antes que j: mayor clave o, en empate, menor indice. T = O(1)."""
        return self.clave[i] > self.clave[j] or (self.clave[i] == self.clave[j] and i < j)

    def _poner(self, t: int, i: int) -> None:
        self._h[t] = i
        self.pos[i] = t + 1

    def _subir(self, t: int) -> None:
        """Sube el elemento de la posicion t hasta su lugar. T = O(1 + log n)."""
        i = self._h[t]
        while t > 0 and self._precede(i, self._h[(t - 1) // 2]):
            self._poner(t, self._h[(t - 1) // 2])
            t = (t - 1) // 2
        self._poner(t, i)

    def _bajar(self, t: int) -> None:
        """Baja el elemento de la posicion t hasta su lugar (Max-Heapify). T = O(1 + log n)."""
        i, n = self._h[t], len(self._h)
        while 2 * t + 1 < n:
            h = 2 * t + 1
            if h + 1 < n and self._precede(self._h[h + 1], self._h[h]):
                h += 1
            if not self._precede(self._h[h], i):
                break
            self._poner(t, self._h[h])
            t = h
        self._poner(t, i)

    def maximo(self) -> tuple:
        """(clave, i) de la raiz, sin extraer. Pre: no vacio. T = O(1)."""
        return self.clave[self._h[0]], self._h[0]

    def extraer_max(self) -> int:
        """Saca la raiz y pone su pos en 0. Pre: no vacio. T = O(1 + log n)."""
        i = self._h[0]
        ultimo = self._h.pop()
        self.pos[i] = 0
        if self._h:
            self._poner(0, ultimo)
            self._bajar(0)
        return i

    def cambiar_clave(self, i: int, k: float) -> None:
        """Pre: i esta en el monticulo. Pos: su clave es k y el monticulo es valido. T = O(1 + log n)."""
        vieja, self.clave[i] = self.clave[i], k
        if k > vieja:
            self._subir(self.pos[i] - 1)
        elif k < vieja:
            self._bajar(self.pos[i] - 1)


@dataclass
class PasoVoraz:
    """Una unidad del voraz real: clave A_p(x) leida y utilidad U^co acumulada (suma de claves, vc:prop-vc(b))."""

    paso: int
    nodo: int                # indice local
    x_antes: int
    ganancia: float
    utilidad_acum: float


def clave_agregar(a_p: float, x_p: int, s_p: int, V_p: float, c: float) -> float:
    """A_p(x) = g_p(x_p)(1 - c s_p) - c V_p = U^co(x+e_p) - U^co(x) (vc:lem-incr(a)). T = O(1)."""
    return ganancia_marginal(a_p, x_p) * (1.0 - c * s_p) - c * V_p


def clave_quitar(a_p: float, x_p: int, s_p: int, V_p: float, c: float) -> float:
    """D_p(x) = -g_p(x_p-1)(1 - c s_p) + c V_p = U^co(x-e_p) - U^co(x) (vc:lem-incr(b)). Pre: x_p >= 1. T = O(1)."""
    return -ganancia_marginal(a_p, x_p - 1) * (1.0 - c * s_p) + c * V_p


def voraz_competencia(a: list, r: list, B: int, gamma: float, ady: list) -> tuple:
    """Algoritmo vc:alg-vc (VorazCompetencia): ganancia marginal real con actualizacion incremental de s y V.

    Pre: a_i > 0; r_i entero >= 0; B >= 0 (B = 0 => x = 0, VC-5); 0 <= gamma <= 1; ady simetrica y sin lazos.
    Pos: (x, traza) con x factible y U^co(x) >= U^co(y) para todo y factible con y >= x (vc:prop-vc).
    Invariante: s[i] = s_i(x), V[i] = V_i(x), y el monticulo contiene exactamente los i con x_i < r_i con clave A_i(x).
    T(n, B, Delta) = O(n + B (Delta+1)(1 + log n)) (monticulo indexado, como en el texto).
    """
    n = len(a)
    x = [0] * n
    if B == 0:
        return x, []
    c = gamma / B
    s, V = [0] * n, [0.0] * n
    Q = MonticuloIndexado([(ganancia_marginal(a[i], 0), i) for i in range(n) if r[i] > 0], n)
    b, u, traza = 0, 0.0, []
    while b < B and len(Q) and Q.maximo()[0] > EPS_MEJORA:     # el texto dice > 0; la tolerancia evita ruido (VC-6)
        A, p = Q.maximo()
        x[p] += 1
        b += 1
        u += A
        traza.append(PasoVoraz(b, p, x[p] - 1, A, u))
        if x[p] == r[p]:
            Q.extraer_max()
        else:
            Q.cambiar_clave(p, clave_agregar(a[p], x[p], s[p], V[p], c))
        g_vieja = ganancia_marginal(a[p], x[p] - 1)
        for q in ady[p]:
            s[q] += 1
            V[q] += g_vieja
            if Q.pos[q] != 0:
                Q.cambiar_clave(q, clave_agregar(a[q], x[q], s[q], V[q], c))
    return x, traza


# ---------------------------------------------------------------- competencia: busqueda local

@dataclass
class Movimiento:
    """Movimiento aplicado: tipo 'agregar' (q), 'quitar' (p) o 'transferir' (p -> q); indices locales."""

    it: int
    tipo: str
    p: int | None
    q: int | None
    ganancia: float
    utilidad: float          # U^co acumulada tras el movimiento


def mover_unidad(a: list, x: list, s: list, V: list, ady: list, i: int, signo: int) -> None:
    """Suma signo (+1/-1) a x_i y restablece s y V de sus vecinos (linea 23 de vc:alg-bl).

    Pre: signo = -1 => x_i >= 1; s y V exactos. Pos: s y V exactos para el nuevo x. T = O(1 + d_S(i)).
    """
    g = ganancia_marginal(a[i], x[i] if signo > 0 else x[i] - 1)
    x[i] += signo
    for q in ady[i]:
        s[q] += signo
        V[q] += signo * g


def mejor_movimiento(a: list, r: list, x: list, s: list, V: list, c: float, b: int, B: int, mady: list,
                     eps: float) -> tuple:
    """Lineas 6-19 de vc:alg-bl: primer mejor movimiento con ganancia > eps. Pos: (ganancia, mov o None).

    Orden de examen: para cada i, agregar i y luego quitar i; despues transferir (p, q) en orden lexicografico.
    T = Theta(n^2).
    """
    n = len(a)
    delta, mov = eps, None
    Ag, Dg = [-math.inf] * n, [-math.inf] * n
    for i in range(n):
        if x[i] < r[i]:
            Ag[i] = clave_agregar(a[i], x[i], s[i], V[i], c)
        if x[i] > 0:
            Dg[i] = clave_quitar(a[i], x[i], s[i], V[i], c)
        if b < B and Ag[i] > delta:
            delta, mov = Ag[i], ("agregar", None, i)
        if Dg[i] > delta:
            delta, mov = Dg[i], ("quitar", i, None)
    for p in range(n):
        for q in range(n):
            if p != q and x[p] > 0 and x[q] < r[q]:
                d = Dg[p] + Ag[q]
                if mady[p][q]:
                    d += c * (ganancia_marginal(a[q], x[q]) + ganancia_marginal(a[p], x[p] - 1))
                if d > delta:
                    delta, mov = d, ("transferir", p, q)
    return delta, mov


def busqueda_local(a: list, r: list, B: int, gamma: float, ady: list, mady: list, x_ini: list,
                   kmax: int | None = None, eps: float = EPS_MEJORA) -> tuple:
    """Algoritmo vc:alg-bl (BusquedaLocal): agregar, quitar o transferir una unidad; mejor mejora > eps.

    Pre: x_ini factible; gamma >= 0; kmax >= 0 (None: B, VC-6); eps > 0; ady y mady el mismo grafo simetrico sin
    lazos. Pos: (x, movimientos) con x factible, U^co(x) >= U^co(x_ini) + it*eps y, si it < kmax, ningun movimiento
    de una unidad mejora mas de eps (vc:prop-bl). x_ini no se modifica. B = 0: devuelve una copia de x_ini.
    T = Theta(n + m_S + R n^2), R <= kmax pasadas.
    """
    n = len(a)
    x = list(x_ini)
    if B == 0:
        return x, []
    kmax = B if kmax is None else kmax
    c = gamma / B
    b = sum(x)
    s = [sum(x[j] for j in ady[i]) for i in range(n)]
    V = [sum(utilidad(a[j], x[j]) for j in ady[i]) for i in range(n)]
    u = utilidad_competencia(a, x, B, gamma, ady)
    traza: list = []
    while len(traza) < kmax:
        delta, mov = mejor_movimiento(a, r, x, s, V, c, b, B, mady, eps)
        if mov is None:
            break
        tipo, p, q = mov
        if p is not None:
            mover_unidad(a, x, s, V, ady, p, -1)
            b -= 1
        if q is not None:
            mover_unidad(a, x, s, V, ady, q, +1)
            b += 1
        u += delta
        traza.append(Movimiento(len(traza) + 1, tipo, p, q, delta, u))
    return x, traza


# ---------------------------------------------------------------- competencia: heuristica H y su certificado

@dataclass
class ResultadoCompetencia:
    """Salida de ``heuristica_competencia`` (listas alineadas con S)."""

    reparto_A: ResultadoReparto  # x^A: voraz de la Parte 1 (ignora la competencia)
    xB: list                     # voraz real (vc:alg-vc)
    traza_B: list
    yA: list
    movs_A: list
    yB: list
    movs_B: list
    u_xA: float
    u_xB: float
    u_yA: float
    u_yB: float
    x: list                      # x^H
    utilidad: float              # U^co(x^H)
    origen: str                  # 'xA' o 'xB': arranque de la busqueda local ganadora
    opt0: float                  # OPT_0 (sin competencia)
    rho: float | None
    razon: float | None          # U^co(x^H) / OPT_0 (None si OPT_0 = 0)
    unidades_traza: int          # unidades netas segun la traza del arranque ganador


def _unidades(inicial: int, movs: list) -> int:
    """Unidades netas tras los movimientos (agregar +1, quitar -1). T = O(|movs|)."""
    return inicial + sum((m.tipo == "agregar") - (m.tipo == "quitar") for m in movs)


def heuristica_competencia(a: list, r: list, B: int, gamma: float, ady: list, mady: list,
                           kmax: int | None = None, eps: float = EPS_MEJORA) -> ResultadoCompetencia:
    """Algoritmo vc:alg-heur (heuristica H), lineas 2-9: la mejor de las busquedas locales desde x^A y x^B.

    Pre: a_i > 0; r_i entero >= 0; B >= 0 (B = 0 => x = 0); 0 <= gamma <= 1; n = 0 permitido (todo vacio).
    Pos: x^H factible y U^co(x^H) >= rho OPT_0 >= rho OPT_gamma (vc:teo-heur(a)); en empate exacto gana y^B.
    T = O(n^2 + B (Delta+1)(1 + log n) + Kmax n^2); con Kmax = B, O((B+1) n^2).
    """
    rep = asignar(a, r, B)
    opt0 = float(rep.utilidad)
    xB, traza_B = voraz_competencia(a, r, B, gamma, ady)
    yA, movs_A = busqueda_local(a, r, B, gamma, ady, mady, rep.x, kmax, eps)
    yB, movs_B = busqueda_local(a, r, B, gamma, ady, mady, xB, kmax, eps)
    u = [utilidad_competencia(a, z, B, gamma, ady) for z in (rep.x, xB, yA, yB)]
    gana_A = u[2] > u[3]
    uH = u[2] if gana_A else u[3]
    unidades = _unidades(len(rep.traza), movs_A) if gana_A else _unidades(len(traza_B), movs_B)
    return ResultadoCompetencia(rep, xB, traza_B, yA, movs_A, yB, movs_B, u[0], u[1], u[2], u[3],
                                list(yA if gana_A else yB), uH, "xA" if gana_A else "xB", opt0,
                                rho_garantia(gamma, B), uH / opt0 if opt0 > 0 else None, unidades)


def certificar_competencia(res: ResultadoCompetencia, a: list, r: list, B: int, gamma: float, ady: list) -> dict:
    """Certificado por ejecucion: x^H factible, OPT_0 certificado por dualidad y rho OPT_0 <= U(x^H) <= OPT_0.

    La desigualdad de la izquierda es vc:teo-heur(a) y la de la derecha vc:prop-cota; U(x^H) se reevalua
    directamente. Pre: listas alineadas con S. Pos: dict JSON-able con ok (tolerancia relativa 1e-9).
    T = Theta(n + m_S).
    """
    x = res.x
    factible = len(x) == len(r) and all(0 <= x[i] <= r[i] for i in range(len(r))) and sum(x) <= B
    u = utilidad_competencia(a, x, B, gamma, ady)
    dual = cert.certificar_reparto(a, r, B, res.reparto_A)
    tol = TOL * max(1.0, abs(res.opt0))
    inf = 0.0 if res.rho is None else res.rho * res.opt0
    cota_inf, cota_sup = inf <= u + tol, u <= res.opt0 + tol
    return {"factible": bool(factible), "dualidad_OPT_0": dual, "OPT_0": res.opt0, "rho": res.rho,
            "rho_OPT_0": inf, "U_xH": u, "cumple_cota_inferior": bool(cota_inf),
            "cumple_cota_superior": bool(cota_sup), "razon_certificada": res.razon, "tolerancia": TOL,
            "ok": bool(factible and dual["ok"] and cota_inf and cota_sup and abs(u - res.utilidad) <= tol)}


# ---------------------------------------------------------------- cadena de T rondas

@dataclass
class RondaRelacionada:
    """Una ronda de la variante. Indices globales en S, x, topes y rem_antes; listas locales alineadas con S."""

    t: int
    disponibles: list
    S: list
    seleccion: ResultadoSeleccion
    f: float
    costo: int
    rem_antes: list
    topes: list
    detalle: ResultadoAditivo | ResultadoCompetencia
    x: dict
    utilidad: float
    ady: list
    xP1: list                    # reparto de la Parte 1 (ignora la relacion) con los mismos topes, para comparar
    u_xP1: float                 # su utilidad con la relacion
    verificacion: list = field(default_factory=list)
    cert_reparto: dict = field(default_factory=dict)
    cert_seleccion: dict = field(default_factory=dict)
    exacto: dict | None = None


@dataclass
class CorridaRelacionada:
    """Las T rondas de la variante, con parametros, tiempos (s) y veredicto global ``ok``."""

    inst: Instancia
    relacion: str
    gamma: float
    beneficiarios: str
    modo: str
    q: float
    politica: str
    seed: int
    rondas: list
    gasto_total: list
    verificacion_global: list
    tiempos: dict
    ok: bool = True

    @property
    def utilidad_total(self) -> float:
        return sum(r.utilidad for r in self.rondas)


def validar_parametros(relacion: str, gamma: float, beneficiarios: str, modo: str, q: float, politica: str,
                       N: int = 1) -> None:
    """Lanza ValueError con mensaje claro si un parametro no es valido. T = O(1).

    VC-4: aditiva, gamma >= 0 (y finito); competencia, 0 <= gamma <= 1 (vc:prop-factor).
    """
    if relacion not in RELACIONES:
        raise ValueError(f"relacion '{relacion}' invalida; use {RELACIONES}")
    if beneficiarios not in BENEFICIARIOS:
        raise ValueError(f"beneficiarios '{beneficiarios}' invalido; use {BENEFICIARIOS}")
    if modo not in MODOS:
        raise ValueError(f"modo '{modo}' invalido; use {MODOS}")
    if politica not in rounds.POLITICAS:
        raise ValueError(f"politica '{politica}' invalida; use {rounds.POLITICAS}")
    if not 0.0 <= q < 1.0:
        raise ValueError(f"q debe estar en [0,1), se recibio {q}")
    if relacion == "competencia" and not 0.0 <= gamma <= 1.0:
        raise ValueError(f"en la relacion 'competencia' gamma debe estar en [0,1], se recibio {gamma}")
    if relacion == "aditiva" and not (gamma >= 0.0 and math.isfinite(gamma * N)):
        raise ValueError(f"en la relacion 'aditiva' gamma debe ser >= 0 y finito, se recibio {gamma}")


def _repartir(inst: Instancia, relacion: str, gamma: float, beneficiarios: str, aris: list, S: list,
              topes: list, ady: list, mady: list) -> tuple:
    """Reparto de una ronda segun la relacion. Pos: (detalle, x local, utilidad, unidades segun la traza).

    T: la de vc:alg-aditivo o la de vc:alg-heur.
    """
    if relacion == "aditiva":
        W_set = S if beneficiarios == "S" else list(range(inst.N))
        det = reparto_aditivo(inst, aris, S, topes, gamma, W_set)
        return det, det.reparto.x, det.u_agrupada, len(det.reparto.traza)
    det = heuristica_competencia([float(inst.a[i]) for i in S], [topes[i] for i in S], inst.B, gamma, ady, mady)
    return det, det.x, det.utilidad, det.unidades_traza


def _ronda(inst: Instancia, t: int, rem: list, disp: list, aris: list, relacion: str, gamma: float,
           beneficiarios: str, modo: str, politica: str, tiempos: dict) -> RondaRelacionada:
    """Una ronda: seleccion y topes como ``rounds.ejecutar``, reparto de la variante, verificacion y certificados.

    Pre: rem = topes restantes; disp = disponibles crecientes. Pos: no modifica rem; suma sus tiempos a ``tiempos``.
    T = seleccion + O(N + m + n^2) [subgrafo] + reparto de la variante + O(N) [verificacion] + LP de la seleccion.
    """
    n = inst.N
    mask = np.zeros(n, dtype=bool)
    mask[disp] = True
    t0 = time.perf_counter()
    sel = seleccionar(inst.W, inst.a, inst.c, mask, inst.k, inst.L, modo)
    t1 = time.perf_counter()
    S = sorted(sel.mejor.S)
    if politica == "uniforme":
        topes = [min(rem[i], math.ceil(rem[i] / (inst.T - t + 1))) for i in range(n)]
    else:
        topes = list(rem)
    ady, mady = subgrafo(n, aris, S)
    det, x_loc, u, unidades = _repartir(inst, relacion, gamma, beneficiarios, aris, S, topes, ady, mady)
    t2 = time.perf_counter()
    x = {S[p]: x_loc[p] for p in range(len(S))}
    ver = rounds.verificar_ronda(inst, modo, S, x, topes, disp, rem, unidades_traza=unidades)
    dif_f = abs(f_directa(inst.W, inst.a, S) - sel.mejor.f)
    ver.append(rounds._chk("f incremental = f directa", "coherencia numerica", dif_f, TOL, True,
                           dif_f <= TOL * max(1.0, sel.mejor.f)))
    t3 = time.perf_counter()
    a_s, r_s = [float(inst.a[i]) for i in S], [topes[i] for i in S]
    if relacion == "aditiva":
        c_rep = certificar_aditivo(det, r_s, inst.B)
        xP1 = asignar(a_s, r_s, inst.B).x
        uP1 = utilidad_aditiva_agrupada(a_s, det.d, gamma, xP1)
    else:
        c_rep = certificar_competencia(det, a_s, r_s, inst.B, gamma, ady)
        xP1, uP1 = list(det.reparto_A.x), det.u_xA
    kmax, Lmax = limites(modo, inst.k, inst.L, len(disp))
    c_sel = cert.certificar_seleccion(inst.W, inst.a, inst.c, S, mask, kmax, Lmax, sel.mejor.f)
    t4 = time.perf_counter()
    for fase, dt in (("seleccion", t1 - t0), ("reparto", t2 - t1), ("verificacion", t3 - t2),
                     ("certificados", t4 - t3)):
        tiempos[fase] += dt
    return RondaRelacionada(t, disp, S, sel, sel.mejor.f, sum(inst.c[i] for i in S), list(rem), topes, det, x, u,
                            ady, xP1, uP1, ver, c_rep, c_sel)


def ejecutar_relacionados(inst: Instancia, relacion: str, gamma: float = GAMMA_POR_DEFECTO,
                          beneficiarios: str = "S", modo: str = "ambos", q: float = 0.0, seed: int = 20261105,
                          politica: str = "concentrado") -> CorridaRelacionada:
    """Las T rondas de ``rounds.ejecutar`` con el reparto sustituido por el de la variante (D-08, vc:obs-p2).

    La seleccion S_t y los topes se calculan igual que en ``rounds.ejecutar`` (misma semilla y mismo orden de
    sorteos); los topes restantes se descuentan con el reparto de la VARIANTE, asi que desde la ronda 2 la
    seleccion y los topes pueden diferir de los de ``run``. Determinista dado el conjunto de argumentos.
    Pre: parametros validos (si no, ValueError). Pos: CorridaRelacionada con verificacion y certificados por ronda.
    T = Theta(N^2) [aristas] + T_rondas * (T de ``_ronda``).
    """
    validar_parametros(relacion, gamma, beneficiarios, modo, q, politica, inst.N)
    rng = random.Random(seed)
    n = inst.N
    rem, gasto = list(inst.R), [0] * n
    tiempos = {"seleccion": 0.0, "reparto": 0.0, "verificacion": 0.0, "certificados": 0.0}
    t_ini = time.perf_counter()
    aris = aristas(inst)
    lista: list = []
    for t in range(1, inst.T + 1):
        disp = [i for i in range(n) if rem[i] > 0 and (q <= 0 or rng.random() >= q)]
        r = _ronda(inst, t, rem, disp, aris, relacion, gamma, beneficiarios, modo, politica, tiempos)
        lista.append(r)
        for i in r.S:
            rem[i] -= r.x[i]
            gasto[i] += r.x[i]
    glob = [rounds._chk("sum_t x_it<=R_i", "presupuesto total del nodo en las T rondas",
                        [inst.ids[i] for i in range(n) if gasto[i] > inst.R[i]], [], True,
                        all(gasto[i] <= inst.R[i] for i in range(n)))]
    tiempos["pipeline_total"] = time.perf_counter() - t_ini
    cor = CorridaRelacionada(inst, relacion, gamma, beneficiarios, modo, q, politica, seed, lista, gasto, glob,
                             tiempos)
    cor.ok = bool(all(ch["cumple"] for r in lista for ch in r.verificacion) and all(ch["cumple"] for ch in glob)
                  and all(r.cert_reparto.get("ok") and r.cert_seleccion.get("ok") for r in lista))
    return cor
