"""Motor matemático de Splines Cúbicos Naturales y Eliminación Gaussiana."""

import numpy as np


def construir_matriz_A(h: np.ndarray) -> np.ndarray:
    """Construye la matriz tridiagonal A para los nodos internos de un spline natural."""
    m = len(h) - 1  # n - 2 incógnitas internas
    A = np.zeros((m, m), dtype=float)
    for i in range(m):
        A[i, i] = 2.0 * (h[i] + h[i + 1])
        if i < m - 1:
            A[i, i + 1] = h[i + 1]
        if i > 0:
            A[i, i - 1] = h[i]
    return A


def construir_vector_B(delta: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Construye el vector independiente B para cualquier eje a partir de sus diferencias."""
    m = len(h) - 1
    B = np.zeros(m, dtype=float)
    for i in range(m):
        B[i] = 6.0 * ((delta[i + 1] / h[i + 1]) - (delta[i] / h[i]))
    return B


def eliminacion_gaussiana(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Resuelve Ax = B mediante eliminación gaussiana con pivoteo parcial sin mutar entradas."""
    Mat = np.array(A, dtype=float, copy=True)
    Vec = np.array(B, dtype=float, copy=True)
    n = len(Vec)

    for k in range(n):
        fila_mayor = k + int(np.argmax(np.abs(Mat[k:, k])))
        if fila_mayor != k:
            Mat[[k, fila_mayor]] = Mat[[fila_mayor, k]]
            Vec[k], Vec[fila_mayor] = Vec[fila_mayor], Vec[k]

        pivote = Mat[k, k]
        if abs(pivote) < 1e-12:
            raise ValueError(f"Pivote cercano a cero en fila {k}; sistema singular.")

        for i in range(k + 1, n):
            factor = Mat[i, k] / pivote
            Mat[i, k:] -= factor * Mat[k, k:]
            Vec[i] -= factor * Vec[k]

    x = np.zeros(n, dtype=float)
    for k in range(n - 1, -1, -1):
        suma = Vec[k] - np.dot(Mat[k, k + 1 :], x[k + 1 :])
        x[k] = suma / Mat[k, k]
    return x


def calcular_coeficientes(ti: np.ndarray, valores: np.ndarray, M: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Calcula los coeficientes (a, b, c, d) de S_i(t) = a*dt^3 + b*dt^2 + c*dt + d por tramo."""
    num_tramos = len(ti) - 1
    coef = np.zeros((num_tramos, 4), dtype=float)
    for i in range(num_tramos):
        coef[i, 0] = (M[i + 1] - M[i]) / (6.0 * h[i])
        coef[i, 1] = M[i] / 2.0
        coef[i, 2] = ((valores[i + 1] - valores[i]) / h[i]) - ((2.0 * h[i] * M[i] + h[i] * M[i + 1]) / 6.0)
        coef[i, 3] = valores[i]
    return coef


def calcular_spline_natural(ti: np.ndarray, valores: np.ndarray):
    """Calcula el spline cúbico natural completo para un conjunto de nodos (ti, valores).

    Retorna:
        coef: Matriz (n-1, 4) con coeficientes [a, b, c, d].
        M: Vector (n,) de segundas derivadas (M[0] = M[-1] = 0).
        A: Matriz tridiagonal (n-2, n-2).
        B: Vector independiente (n-2,).
    """
    ti = np.asarray(ti, dtype=float)
    valores = np.asarray(valores, dtype=float)
    if len(ti) != len(valores) or len(ti) < 3:
        raise ValueError("Se requieren al menos 3 nodos con igual longitud en ti y valores.")
    if np.any(np.diff(ti) <= 0):
        raise ValueError("Los nodos independientes ti deben ser estrictamente crecientes.")

    h = np.diff(ti)
    delta = np.diff(valores)
    A = construir_matriz_A(h)
    B = construir_vector_B(delta, h)

    M = np.zeros(len(ti), dtype=float)
    M[1:-1] = eliminacion_gaussiana(A, B)
    coef = calcular_coeficientes(ti, valores, M, h)
    return coef, M, A, B


def _indice_tramo(t_obj: float, ti: np.ndarray) -> int:
    """Encuentra el índice de tramo i tal que ti[i] <= t_obj <= ti[i+1]."""
    if t_obj < ti[0] or t_obj > ti[-1]:
        raise ValueError(f"t={t_obj} está fuera del dominio [{ti[0]}, {ti[-1]}].")
    idx = int(np.searchsorted(ti[1:-1], t_obj, side="right"))
    return min(idx, len(ti) - 2)


def evaluar_spline(t_obj: float, ti: np.ndarray, coef: np.ndarray) -> float:
    """Evalúa S(t) en un punto escalar t_obj."""
    i = _indice_tramo(float(t_obj), ti)
    dt = float(t_obj) - ti[i]
    a, b, c, d = coef[i]
    return float(a * dt**3 + b * dt**2 + c * dt + d)


def evaluar_cinematica_spline(t_array: np.ndarray, ti: np.ndarray, coef: np.ndarray):
    """Evalúa posición S(t), primera derivada S'(t) y segunda derivada S''(t) analíticas."""
    t_array = np.asarray(t_array, dtype=float)
    pos = np.empty_like(t_array)
    vel = np.empty_like(t_array)
    acel = np.empty_like(t_array)

    for k, t_val in enumerate(t_array):
        i = _indice_tramo(float(t_val), ti)
        dt = float(t_val) - ti[i]
        a, b, c, d = coef[i]
        pos[k] = a * dt**3 + b * dt**2 + c * dt + d
        vel[k] = 3.0 * a * dt**2 + 2.0 * b * dt + c
        acel[k] = 6.0 * a * dt + 2.0 * b

    return pos, vel, acel
