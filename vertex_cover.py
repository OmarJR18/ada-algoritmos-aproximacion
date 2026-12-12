"""
Vertex Cover (Cobertura de Vértices Mínima):
  - vertex_cover_2approx: algoritmo 2-aproximado en O(V + E).
  - vertex_cover_fuerza_bruta: búsqueda exacta probando subconjuntos por tamaño.
  - es_cobertura_valida: comprueba si todas las aristas están cubiertas.
"""

from __future__ import annotations

import itertools
import random
from typing import List, Sequence, Set, Tuple

Arista = Tuple[int, int]


def es_cobertura_valida(cobertura: Set[int], aristas: Sequence[Arista]) -> bool:
    """Devuelve True si toda arista (u, v) tiene al menos un extremo en cobertura."""
    return all((u in cobertura or v in cobertura) for u, v in aristas)


def vertex_cover_2approx(
    n: int,
    aristas: Sequence[Arista],
) -> Tuple[Set[int], List[Arista]]:
    """
    2-aproximación para Vertex Cover en O(V + E).

    Toma una arista aún no cubierta (u, v), agrega ambos extremos a C y descarta
    todas las aristas incidentes a u o a v (marcando ambos vértices como cubiertos).
    Devuelve (cobertura C, aristas_elegidas A).
    """
    cubierto = [False] * n
    cobertura: Set[int] = set()
    aristas_elegidas: List[Arista] = []

    for u, v in aristas:
        if not cubierto[u] and not cubierto[v]:
            cubierto[u] = True
            cubierto[v] = True
            cobertura.add(u)
            cobertura.add(v)
            aristas_elegidas.append((u, v))

    return cobertura, aristas_elegidas


def vertex_cover_fuerza_bruta(n: int, aristas: Sequence[Arista]) -> Set[int]:
    """
    Fuerza bruta exacta: prueba subconjuntos de vértices de tamaño creciente
    (0, 1, 2, ..., n) hasta hallar el más pequeño que cubre todas las aristas.
    Peor caso: O(2^n * E).
    """
    for tam in range(n + 1):
        for subconjunto in itertools.combinations(range(n), tam):
            candidato = set(subconjunto)
            if es_cobertura_valida(candidato, aristas):
                return candidato
    return set(range(n))


def generar_grafo_aleatorio(n: int, p: float, rng: random.Random) -> List[Arista]:
    """Genera un grafo no dirigido aleatorio con probabilidad de arista p."""
    aristas: List[Arista] = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                aristas.append((u, v))
    if not aristas and n >= 2:
        aristas.append((0, 1))
    rng.shuffle(aristas)
    return aristas


if __name__ == "__main__":
    rng = random.Random(42)
    n_demo = 10
    aristas_demo = generar_grafo_aleatorio(n_demo, 0.35, rng)
    opt = vertex_cover_fuerza_bruta(n_demo, aristas_demo)
    apx, elegidas = vertex_cover_2approx(n_demo, aristas_demo)
    assert es_cobertura_valida(opt, aristas_demo)
    assert es_cobertura_valida(apx, aristas_demo)
    assert len(apx) <= 2 * len(opt)
    print(
        f"[VC] n={n_demo}, |E|={len(aristas_demo)} | "
        f"Óptimo={len(opt)}, 2-Aprox={len(apx)} (|A|={len(elegidas)}), "
        f"razón={len(apx)/len(opt):.3f} <= 2.0"
    )
