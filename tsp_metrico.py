"""
TSP Métrico (Problema del Viajante con desigualdad triangular):
  - prim_mst: construye el Árbol de Expansión Mínima (MST) en O(V^2).
  - recorrido_preorden: recorre el MST en preorden (DFS).
  - tsp_2approx: 2-aproximación basada en MST + preorden en O(V^2).
  - tsp_fuerza_bruta: búsqueda exacta probando las (n-1)! permutaciones.
"""

from __future__ import annotations

import itertools
import math
import random
from typing import List, Sequence, Tuple

MatrizDist = List[List[float]]
Punto = Tuple[float, float]


def generar_ciudades(
    n: int,
    rng: random.Random,
    escala: float = 100.0,
) -> Tuple[List[Punto], MatrizDist]:
    """
    Genera n ciudades aleatorias en el plano 2D y su matriz de distancias euclidianas.
    Al usar distancia euclidiana, la desigualdad triangular se cumple siempre.
    """
    puntos = [(rng.uniform(0.0, escala), rng.uniform(0.0, escala)) for _ in range(n)]
    dist = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d = math.hypot(puntos[i][0] - puntos[j][0], puntos[i][1] - puntos[j][1])
            dist[i][j] = d
            dist[j][i] = d
    return puntos, dist


def costo_recorrido(tour: Sequence[int], dist: MatrizDist) -> float:
    """Suma las distancias del ciclo [v0, v1, ..., v_{n-1}] volviendo a v0."""
    n = len(tour)
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def prim_mst(dist: MatrizDist, raiz: int = 0) -> Tuple[List[List[int]], float]:
    """Construye el MST con el algoritmo de Prim en O(V^2)."""
    n = len(dist)
    visitado = [False] * n
    min_dist = [math.inf] * n
    padre = [-1] * n
    min_dist[raiz] = 0.0

    for _ in range(n):
        # Elegir el vértice no visitado más cercano al árbol actual
        u = min((v for v in range(n) if not visitado[v]), key=lambda v: min_dist[v])
        visitado[u] = True

        # Actualizar distancias a los vecinos no visitados
        for v in range(n):
            if not visitado[v] and dist[u][v] < min_dist[v]:
                min_dist[v] = dist[u][v]
                padre[v] = u

    hijos: List[List[int]] = [[] for _ in range(n)]
    costo_mst = 0.0
    for v in range(n):
        if padre[v] != -1:
            hijos[padre[v]].append(v)
            costo_mst += dist[padre[v]][v]

    return hijos, costo_mst


def recorrido_preorden(hijos: Sequence[Sequence[int]], nodo: int, orden: List[int]) -> None:
    """Recorrido en preorden (DFS): visita el nodo y luego cada uno de sus hijos."""
    orden.append(nodo)
    for vecino in hijos[nodo]:
        recorrido_preorden(hijos, vecino, orden)


def tsp_2approx(dist: MatrizDist, raiz: int = 0) -> Tuple[List[int], float, float]:
    """
    2-aproximación para TSP métrico:
      1. Construir el MST con Prim.
      2. Recorrer el MST en preorden y cerrar el ciclo en la raíz.
    Devuelve (tour, costo_tour, costo_mst).
    """
    hijos, costo_mst = prim_mst(dist, raiz=raiz)
    tour: List[int] = []
    recorrido_preorden(hijos, raiz, tour)
    costo_tour = costo_recorrido(tour, dist)
    return tour, costo_tour, costo_mst


def tsp_fuerza_bruta(dist: MatrizDist) -> Tuple[List[int], float]:
    """
    Fuerza bruta exacta: fija la ciudad 0 como inicio y evalúa las (n-1)!
    permutaciones de las demás ciudades. Complejidad: O(n!).
    """
    n = len(dist)
    mejor_costo = math.inf
    mejor_tour: List[int] = []

    for perm in itertools.permutations(range(1, n)):
        tour = [0, *perm]
        costo = costo_recorrido(tour, dist)
        if costo < mejor_costo:
            mejor_costo = costo
            mejor_tour = tour

    return mejor_tour, mejor_costo


if __name__ == "__main__":
    rng = random.Random(42)
    _, dist = generar_ciudades(8, rng)
    tour_opt, c_opt = tsp_fuerza_bruta(dist)
    tour_apx, c_apx, c_mst = tsp_2approx(dist)
    assert c_mst <= c_opt + 1e-9
    assert c_apx <= 2.0 * c_opt + 1e-9
    print(
        f"[TSP] n=8 | MST={c_mst:.2f} <= Óptimo={c_opt:.2f} <= "
        f"2-Aprox={c_apx:.2f} <= 2*MST={2*c_mst:.2f} | "
        f"razón={c_apx/c_opt:.3f} <= 2.0"
    )
