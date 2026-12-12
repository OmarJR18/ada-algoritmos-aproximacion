"""
Algoritmos para TSP Metrico (Problema del Viajante con Desigualdad Triangular):
  1. Algoritmo 2-aproximado basado en MST (Prim O(V^2) + recorrido en preorden + atajos).
  2. Fuerza bruta exacta O((n-1)!/2) aprovechando la simetria del ciclo no dirigido.
  3. Generador de instancias euclidianas 2D (satisfacen desigualdad triangular).
  4. Caso ajustado (tight example) con metrica de grafo donde razon = (2n-2)/(n+(n-2)e) -> 2.
  5. Contraejemplo no metrico para mostrar por que la desigualdad triangular es indispensable.
"""

from __future__ import annotations

import itertools
import math
import random
from typing import Dict, List, Sequence, Tuple

MatrizDist = List[List[float]]
Punto = Tuple[float, float]


def generar_instancia_euclidiana(
    n: int,
    rng: random.Random,
    escala: float = 100.0,
) -> Tuple[List[Punto], MatrizDist]:
    """Genera n puntos aleatorios en [0, escala]^2 y su matriz de distancias euclidianas."""
    puntos = [(rng.uniform(0.0, escala), rng.uniform(0.0, escala)) for _ in range(n)]
    dist = [[0.0] * n for _ in range(n)]
    for i in range(n):
        xi, yi = puntos[i]
        for j in range(i + 1, n):
            xj, yj = puntos[j]
            d = math.hypot(xi - xj, yi - yj)
            dist[i][j] = d
            dist[j][i] = d
    return puntos, dist


def verificar_desigualdad_triangular(dist: MatrizDist, tol: float = 1e-9) -> bool:
    """Comprueba en O(n^3) que c(u, w) <= c(u, v) + c(v, w) para todo u, v, w."""
    n = len(dist)
    for u in range(n):
        for v in range(n):
            duv = dist[u][v]
            for w in range(n):
                if dist[u][w] > duv + dist[v][w] + tol:
                    return False
    return True


def costo_ciclo(tour: Sequence[int], dist: MatrizDist) -> float:
    """Calcula el costo total del ciclo hamiltoniano [v0, v1, ..., v_{n-1}] (cierra en v0)."""
    n = len(tour)
    total = 0.0
    for i in range(n):
        total += dist[tour[i]][tour[(i + 1) % n]]
    return total


def prim_mst(
    dist: MatrizDist,
    raiz: int = 0,
) -> Tuple[List[List[int]], List[Tuple[int, int, float]], float]:
    """
    Construye el Arbol de Expansion Minima (MST) usando el algoritmo de Prim en O(V^2).
    Retorna:
      - adj: lista de adyacencia dirigida de padre -> hijos (en orden de indice)
      - aristas_mst: lista de tuplas (padre, hijo, peso)
      - costo_mst: suma de pesos del arbol c(T)
    """
    n = len(dist)
    visitado = [False] * n
    clave = [math.inf] * n
    padre = [-1] * n
    clave[raiz] = 0.0

    for _ in range(n):
        # Seleccionar el vertice no visitado con menor clave
        u = -1
        mejor = math.inf
        for v in range(n):
            if not visitado[v] and clave[v] < mejor:
                mejor = clave[v]
                u = v
        visitado[u] = True

        # Relajar distancias a los vecinos no visitados
        fila_u = dist[u]
        for v in range(n):
            if not visitado[v] and fila_u[v] < clave[v]:
                clave[v] = fila_u[v]
                padre[v] = u

    adj: List[List[int]] = [[] for _ in range(n)]
    aristas_mst: List[Tuple[int, int, float]] = []
    costo_mst = 0.0
    for v in range(n):
        if padre[v] != -1:
            p = padre[v]
            w = dist[p][v]
            adj[p].append(v)
            aristas_mst.append((p, v, w))
            costo_mst += w

    # Ordenar hijos para recorrido determinista en preorden
    for hijos in adj:
        hijos.sort()

    return adj, aristas_mst, costo_mst


def recorrido_preorden(adj: Sequence[Sequence[int]], raiz: int = 0) -> List[int]:
    """Recorre el arbol enraizadado en 'raiz' en preorden (iterativo para soportar n grande)."""
    orden: List[int] = []
    pila = [raiz]
    while pila:
        u = pila.pop()
        orden.append(u)
        # Apilar en reversa para visitar hijos de menor a mayor indice
        for v in reversed(adj[u]):
            pila.append(v)
    return orden


def tsp_2approx(dist: MatrizDist, raiz: int = 0) -> Dict[str, object]:
    """
    Algoritmo 2-aproximado para TSP metrico (MST + preorden con atajos).
    Complejidad: O(V^2) con Prim sobre matriz de distancias.

    Garantia teorica:
      c(T) <= c(H*) <= c(H) <= c(W) = 2 * c(T) <= 2 * c(H*)
    """
    adj, aristas_mst, costo_mst = prim_mst(dist, raiz=raiz)
    tour = recorrido_preorden(adj, raiz=raiz)
    costo_tour = costo_ciclo(tour, dist)
    return {
        "tour": tour,
        "costo_tour": costo_tour,
        "costo_mst": costo_mst,
        "costo_doble_arbol": 2.0 * costo_mst,
        "aristas_mst": aristas_mst,
    }


def tsp_fuerza_bruta(dist: MatrizDist) -> Tuple[List[int], float]:
    """
    Fuerza bruta exacta para TSP simetrico en O((n-1)!/2).
    Fija la ciudad 0 como inicio y evalua solo las permutaciones con perm[0] < perm[-1]
    (un ciclo no dirigido tiene el mismo costo en sentido horario y antihorario).
    """
    n = len(dist)
    if n <= 1:
        return list(range(n)), 0.0
    if n == 2:
        return [0, 1], dist[0][1] + dist[1][0]

    mejor_costo = math.inf
    mejor_tour: Tuple[int, ...] = ()
    ciudades = range(1, n)

    for perm in itertools.permutations(ciudades):
        # Evitar evaluar el mismo ciclo en sentido inverso
        if perm[0] > perm[-1]:
            continue
        costo = dist[0][perm[0]] + dist[perm[-1]][0]
        prev = perm[0]
        for actual in perm[1:]:
            costo += dist[prev][actual]
            prev = actual
        if costo < mejor_costo:
            mejor_costo = costo
            mejor_tour = perm

    return [0, *mejor_tour], mejor_costo


def generar_caso_ajustado_tsp_metrico(
    n: int,
    eps: float = 0.001,
) -> Tuple[MatrizDist, float, List[int]]:
    """
    Familia metrica donde el algoritmo MST+preorden alcanza razon -> 2 conforme n crece
    (valido para todo n >= 5):
      - El MST unico es la estrella centrada en 0 con aristas (0, i) de peso 1.
      - Entre hojas, se conectan pares en el orden permutado:
          p = [2, 4, 6, ..., 1, 3, 5, ...]
        con peso (1 + eps). Ningun par consecutivo (i, i+1) queda conectado por (1 + eps).
      - La distancia entre cualquier otro par de hojas es 2 (pasando por 0),
        por ser la metrica de caminos minimos del grafo -> cumple desigualdad triangular.
      - Tour optimo: 0 -> p_1 -> p_2 -> ... -> p_{n-1} -> 0 con costo n + (n - 2)*eps.
      - Tour 2-aprox (preorden 0, 1, 2, ..., n-1, 0): costo 1 + 2(n-2) + 1 = 2n - 2.
      - Razon = (2n - 2) / (n + (n - 2)*eps) -> 2 - 2/n -> 2.
    """
    if n < 5:
        raise ValueError("El caso ajustado requiere n >= 5.")

    # Permutacion p de hojas {1, ..., n-1} sin adyacencias consecutivas (i, i+1)
    pares = [i for i in range(2, n, 2)]
    impares = [i for i in range(1, n, 2)]
    orden_opt = pares + impares

    adyacentes_opt = set()
    for a, b in zip(orden_opt, orden_opt[1:]):
        adyacentes_opt.add((a, b))
        adyacentes_opt.add((b, a))

    dist = [[0.0] * n for _ in range(n)]
    for i in range(1, n):
        dist[0][i] = 1.0
        dist[i][0] = 1.0
    for i in range(1, n):
        for j in range(i + 1, n):
            w = 1.0 + eps if (i, j) in adyacentes_opt else 2.0
            dist[i][j] = w
            dist[j][i] = w

    costo_optimo_teorico = n + (n - 2) * eps
    tour_optimo = [0, *orden_opt]
    return dist, costo_optimo_teorico, tour_optimo


def generar_contraejemplo_no_metrico(M: float = 1000.0) -> MatrizDist:
    """
    Grafo completo de 4 nodos que VIOLA la desigualdad triangular:
      - MST unico: camino 0-1-2-3? Mejor: estrella o camino donde el atajo cuesta M >> 1.
      - Aristas de peso 1: (0, 1), (0, 2), (1, 3), (2, 3) -> ciclo optimo 0-1-3-2-0 cuesta 4.
      - Arista (0, 3) cuesta 1.5, arista (1, 2) cuesta M (viola c(1,2) <= c(1,0)+c(0,2) = 2).
      - Prim desde 0 toma (0,1)=1, (0,2)=1, (1,3)=1 -> MST con hijos de 0: [1, 2], hijo de 1: [3].
      - Preorden: 0 -> 1 -> 3 -> 2 -> 0 (costo 4)? Ajustemos para que el atajo caiga en M!
      - Si aristas del MST son (0,1)=1, (0,2)=1, (2,3)=1 -> preorden: 0 -> 1 -> 2 -> 3 -> 0!
        Aqui el atajo (1, 2) cuesta M!
      - Mientras el ciclo optimo 0 -> 1 -> 3 -> 2 -> 0 usa (1,3)=1.1 y (3,2)=1 y (2,0)=1 -> costo 4.1!
      - Razon = (M + 3.1) / 4.1 -> arbitrariamente grande al crecer M.
    """
    return [
        [0.0, 1.0, 1.0, 1.2],
        [1.0, 0.0, M,   1.1],
        [1.0, M,   0.0, 1.0],
        [1.2, 1.1, 1.0, 0.0],
    ]


if __name__ == "__main__":
    rng = random.Random(42)
    _, dist = generar_instancia_euclidiana(8, rng)
    assert verificar_desigualdad_triangular(dist)
    tour_opt, c_opt = tsp_fuerza_bruta(dist)
    res = tsp_2approx(dist)
    c_apx = float(res["costo_tour"])
    c_mst = float(res["costo_mst"])
    assert c_mst <= c_opt + 1e-9
    assert c_opt <= c_apx + 1e-9
    assert c_apx <= 2.0 * c_mst + 1e-9
    assert c_apx <= 2.0 * c_opt + 1e-9
    print(
        f"[TSP Sanidad] n=8 | c(T)={c_mst:.2f} <= c(H*)={c_opt:.2f} <= "
        f"c(H)={c_apx:.2f} <= 2c(T)={2*c_mst:.2f} | razon={c_apx/c_opt:.3f}"
    )

    # Verificar caso ajustado contra fuerza bruta para n=9
    dist_tight, opt_teo, _ = generar_caso_ajustado_tsp_metrico(9)
    assert verificar_desigualdad_triangular(dist_tight)
    _, opt_fb = tsp_fuerza_bruta(dist_tight)
    res_t = tsp_2approx(dist_tight)
    assert abs(opt_fb - opt_teo) < 1e-9
    print(
        f"[TSP Caso Ajustado] n=9 | c(H*)={opt_fb:.3f}, c(H)={res_t['costo_tour']:.3f}, "
        f"razon={float(res_t['costo_tour'])/opt_fb:.4f} (teorico ~ {2 - 2/9:.4f})"
    )

    # Verificar contraejemplo no metrico
    dist_nm = generar_contraejemplo_no_metrico(1000.0)
    assert not verificar_desigualdad_triangular(dist_nm)
    _, opt_nm = tsp_fuerza_bruta(dist_nm)
    res_nm = tsp_2approx(dist_nm)
    print(
        f"[TSP No Metrico] M=1000 | c(H*)={opt_nm:.2f}, c(H)={res_nm['costo_tour']:.2f}, "
        f"razon={float(res_nm['costo_tour'])/opt_nm:.2f}x (VIOLA cota 2!)"
    )
