"""
Demo rápida en consola (< 1 segundo) para comprobar ambos algoritmos:
  1. Vertex Cover: ejemplo de 6 nodos + grafo aleatorio de 14 nodos.
  2. TSP Métrico: 9 ciudades aleatorias en el plano 2D.

Uso:
    python3 demo.py
"""

from __future__ import annotations

import random
import time

from tsp_metrico import generar_ciudades, tsp_2approx, tsp_fuerza_bruta
from vertex_cover import (
    generar_grafo_aleatorio,
    vertex_cover_2approx,
    vertex_cover_fuerza_bruta,
)


def main() -> None:
    print("=== 1. VERTEX COVER (ejemplo de la diapositiva: 6 nodos) ===")
    nombres = ["A", "B", "C", "D", "E", "F"]
    aristas = [(1, 2), (0, 1), (0, 2), (1, 3), (1, 4), (2, 3), (4, 5)]
    c_apx, elegidas = vertex_cover_2approx(6, aristas)
    c_opt = vertex_cover_fuerza_bruta(6, aristas)
    print("  Aristas elegidas A :", [(nombres[u], nombres[v]) for u, v in elegidas])
    print("  2-Aproximación C   :", sorted(nombres[v] for v in c_apx), f"(|C| = {len(c_apx)})")
    print("  Óptimo exacto C*   :", sorted(nombres[v] for v in c_opt), f"(|C*| = {len(c_opt)})")
    print(f"  Razón obtenida     : {len(c_apx)/len(c_opt):.3f} <= 2.0")

    print("\n=== 2. VERTEX COVER (grafo aleatorio n = 16) ===")
    rng = random.Random(42)
    aristas_16 = generar_grafo_aleatorio(16, 0.35, rng)
    t0 = time.perf_counter()
    opt_16 = vertex_cover_fuerza_bruta(16, aristas_16)
    t1 = time.perf_counter()
    apx_16, _ = vertex_cover_2approx(16, aristas_16)
    t2 = time.perf_counter()
    print(f"  Óptimo |C*| = {len(opt_16):2d} | Fuerza bruta   = {(t1 - t0)*1000:7.3f} ms")
    print(f"  2-Aprox |C| = {len(apx_16):2d} | 2-Aproximación = {(t2 - t1)*1000:7.4f} ms")
    print(f"  Razón       = {len(apx_16)/len(opt_16):.3f} <= 2.0")

    print("\n=== 3. TSP MÉTRICO (9 ciudades euclidianas 2D) ===")
    rng_tsp = random.Random(142)
    _, dist = generar_ciudades(9, rng_tsp, escala=100.0)
    t0 = time.perf_counter()
    tour_opt, c_opt = tsp_fuerza_bruta(dist)
    t1 = time.perf_counter()
    tour_apx, c_apx, c_mst = tsp_2approx(dist)
    t2 = time.perf_counter()
    print(f"  MST c(T)    = {c_mst:.2f}")
    print(f"  Óptimo H*   = {c_opt:.2f} | Fuerza bruta   = {(t1 - t0)*1000:7.2f} ms | tour {tour_opt}")
    print(f"  2-Aprox H   = {c_apx:.2f} | 2-Aproximación = {(t2 - t1)*1000:7.4f} ms | tour {tour_apx}")
    print(f"  Verificación: {c_apx:.2f} <= 2 * {c_mst:.2f} = {2*c_mst:.2f} <= 2 * {c_opt:.2f}")
    print(f"  Razón       = {c_apx/c_opt:.3f} <= 2.0")


if __name__ == "__main__":
    main()
