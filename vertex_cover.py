"""
Algoritmos para Vertex Cover (Cobertura de Vértices Mínima):
  1. Algoritmo 2-aproximado O(V + E): toma arista arbitraria, agrega ambos extremos
     y elimina todas las aristas incidentes; repite hasta cubrir todas las aristas.
  2. Fuerza bruta exacta O(2^n * E): evalúa los 2^n subconjuntos para hallar C*.
  3. Heurística greedy de mayor grado (solo como contraste teórico: NO es 2-aprox).
  4. Generadores de instancias aleatorias y casos ajustados (razón = 2.0 exacta).
"""

from __future__ import annotations

import random
from typing import List, Sequence, Set, Tuple

Arista = Tuple[int, int]


def es_cobertura_valida(cobertura: Set[int], aristas: Sequence[Arista]) -> bool:
    """Verificador polinomial O(E): comprueba que toda arista tenga >= 1 extremo en C."""
    return all((u in cobertura or v in cobertura) for u, v in aristas)


def vertex_cover_2approx(
    n: int,
    aristas: Sequence[Arista],
) -> Tuple[Set[int], List[Arista]]:
    """
    2-aproximación clásica para Vertex Cover (Gavril / Yannakakis).

    Idea:
      C <- vacio, A <- vacio
      Para cada arista (u, v) de E:
          si ni u ni v estan ya en C (equivale a que (u, v) siga en E'):
              agregar (u, v) al matching A
              agregar u y v a C (equivale a borrar toda arista incidente a u o v)
      retornar C y el matching maximal A

    Complejidad temporal: O(V + E).
    Garantia: |C| = 2|A| <= 2|C*|, pues A es un conjunto de aristas disjuntas
    (matching) y cualquier cobertura optima C* debe tomar al menos 1 vertice por arista de A.
    """
    en_cobertura = [False] * n
    cobertura: Set[int] = set()
    matching: List[Arista] = []

    for u, v in aristas:
        if not en_cobertura[u] and not en_cobertura[v]:
            en_cobertura[u] = True
            en_cobertura[v] = True
            cobertura.add(u)
            cobertura.add(v)
            matching.append((u, v))

    return cobertura, matching


def vertex_cover_fuerza_bruta(n: int, aristas: Sequence[Arista]) -> Set[int]:
    """
    Fuerza bruta exhaustiva O(2^n * E) usando mascaras de bits.
    Explora los 2^n subconjuntos de V y conserva una cobertura valida de tamano minimo.
    """
    if not aristas:
        return set()

    # Precalcular mascaras de aristas para evaluar cada subconjunto de forma limpia
    aristas_mask = [(1 << u) | (1 << v) for u, v in aristas]

    mejor_tam = n + 1
    mejor_mask = (1 << n) - 1

    for mask in range(1 << n):
        tam = mask.bit_count()
        if tam >= mejor_tam:
            continue
        # Verificar si mask cubre todas las aristas (al menos un bit en comun por arista)
        cubre_todas = True
        for em in aristas_mask:
            if (mask & em) == 0:
                cubre_todas = False
                break
        if cubre_todas:
            mejor_tam = tam
            mejor_mask = mask

    return {i for i in range(n) if (mejor_mask >> i) & 1}


def vertex_cover_greedy_grado(n: int, aristas: Sequence[Arista]) -> Set[int]:
    """
    Heuristica intuitiva: en cada paso elegir el vertice de mayor grado actual
    y eliminar sus aristas incidentes.

    Nota teorica importante: aunque suele funcionar bien en grafos aleatorios,
    NO es una 2-aproximacion (su factor en el peor caso crece como Omega(log n)).
    """
    pendientes = list(aristas)
    cobertura: Set[int] = set()

    while pendientes:
        grados = [0] * n
        for u, v in pendientes:
            grados[u] += 1
            grados[v] += 1
        # Elegir vertice con grado maximo (desempate determinista por menor indice)
        mejor_v = max(range(n), key=lambda x: (grados[x], -x))
        cobertura.add(mejor_v)
        pendientes = [(u, v) for u, v in pendientes if u != mejor_v and v != mejor_v]

    return cobertura


def generar_grafo_erdos_renyi(
    n: int,
    p: float,
    rng: random.Random,
) -> List[Arista]:
    """Genera un grafo no dirigido aleatorio G(n, p) garantizando al menos una arista."""
    aristas: List[Arista] = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                aristas.append((u, v))
    if not aristas and n >= 2:
        aristas.append((0, 1))
    rng.shuffle(aristas)
    return aristas


def generar_grafo_sparse(
    n: int,
    grado_promedio: float,
    rng: random.Random,
) -> List[Arista]:
    """Genera un grafo disperso con ~ (n * grado_promedio / 2) aristas para pruebas grandes."""
    objetivo = max(1, int(n * grado_promedio / 2))
    vistas: Set[Arista] = set()
    aristas: List[Arista] = []
    while len(aristas) < objetivo:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u == v:
            continue
        if u > v:
            u, v = v, u
        if (u, v) not in vistas:
            vistas.add((u, v))
            aristas.append((u, v))
    return aristas


def generar_caso_ajustado_matching(k: int) -> Tuple[int, List[Arista], int]:
    """
    Grafo k*K2: k aristas completamente disjuntas (n = 2k vertices).
    - Optimo exacto |C*| = k (basta 1 extremo por arista).
    - 2-aproximacion elige las k aristas y agrega ambos extremos: |C| = 2k.
    - Razon exacta: |C| / |C*| = 2.000.
    """
    n = 2 * k
    aristas = [(2 * i, 2 * i + 1) for i in range(k)]
    return n, aristas, k


def generar_caso_ajustado_estrella(hojas: int) -> Tuple[int, List[Arista], int]:
    """
    Grafo estrella K_{1, hojas} (n = hojas + 1 vertices).
    - Optimo exacto |C*| = 1 (solo el centro).
    - 2-aproximacion toma la primera arista (centro, hoja_1) -> |C| = 2.
    - Razon exacta: 2 / 1 = 2.000.
    """
    n = hojas + 1
    aristas = [(0, i) for i in range(1, n)]
    return n, aristas, 1


def generar_contraejemplo_greedy_grado(k: int) -> Tuple[int, List[Arista], int]:
    """
    Construccion clasica bipartita donde el greedy de mayor grado supera el factor 2:
      - Lado izquierdo L: k vertices (cubren todo el grafo -> |C*| <= k).
      - Lado derecho R: bloques de vertices de grado i = k, k-1, ..., 2.
        Para cada grado d en {2, ..., k}, se crean floor(k / d) vertices en R,
        cada uno conectado a d vertices disjuntos de L.
    En cada paso, los vertices de R de grado d tienen grado >= al de los vertices de L
    (o empatan cuando se ordena R primero), obligando al greedy a seleccionar casi todo R:
    |C_greedy| ~= k * H_k = Theta(k log k), mientras |C*| = k.
    """
    # Numerar primero los vertices de R (mayor grado primero) para desempate adversario,
    # y al final los k vertices de L.
    aristas_r_l: List[Tuple[int, List[int]]] = []
    for d in range(k, 1, -1):
        bloques = k // d
        for b in range(bloques):
            vecinos_l = list(range(b * d, (b + 1) * d))
            aristas_r_l.append((d, vecinos_l))

    num_r = len(aristas_r_l)
    n = num_r + k
    aristas: List[Arista] = []
    for idx_r, (_, vecinos_l) in enumerate(aristas_r_l):
        for l_local in vecinos_l:
            aristas.append((idx_r, num_r + l_local))

    return n, aristas, k


if __name__ == "__main__":
    # Verificacion rapida de sanidad
    rng = random.Random(42)
    n_test = 10
    aristas_test = generar_grafo_erdos_renyi(n_test, 0.35, rng)
    c_opt = vertex_cover_fuerza_bruta(n_test, aristas_test)
    c_apx, matching = vertex_cover_2approx(n_test, aristas_test)
    assert es_cobertura_valida(c_opt, aristas_test)
    assert es_cobertura_valida(c_apx, aristas_test)
    assert len(c_apx) == 2 * len(matching) <= 2 * len(c_opt)
    print(
        f"[VC Sanidad] n={n_test}, |E|={len(aristas_test)} | "
        f"|C*|={len(c_opt)}, |C|={len(c_apx)}, |A|={len(matching)}, "
        f"razon={len(c_apx)/len(c_opt):.3f}"
    )

    n_g, e_g, opt_cota = generar_contraejemplo_greedy_grado(12)
    c_greedy = vertex_cover_greedy_grado(n_g, e_g)
    c_apx_g, _ = vertex_cover_2approx(n_g, e_g)
    print(
        f"[Contraejemplo Greedy Grado] k=12 (|C*|<=12), n={n_g}, |E|={len(e_g)} | "
        f"|C_greedy|={len(c_greedy)} (razon>={len(c_greedy)/opt_cota:.2f}) vs "
        f"|C_2approx|={len(c_apx_g)} (razon>={len(c_apx_g)/opt_cota:.2f})"
    )
