"""
Demo interactiva de consola (~60 s) para la exposicion de ADA:
  1. Vertex Cover: muestra paso a paso la 2-aproximacion y compara con fuerza bruta.
  2. TSP Metrico: construye el MST con Prim, calcula preorden + atajos y verifica
     la cadena c(T) <= c(H*) <= c(H) <= 2*c(T) <= 2*c(H*).
  3. Casos limite: muestra razon = 2.000 en VC, razon -> 2.0 en TSP metrico,
     y ruptura de la cota cuando falla la desigualdad triangular o el greedy por grado.
  4. Contraste de velocidad en vivo: fuerza bruta vs 2-aproximacion.

Ejecucion:
    python3 demo.py
"""

from __future__ import annotations

import random
import time

from tsp_metrico import (
    generar_caso_ajustado_tsp_metrico,
    generar_contraejemplo_no_metrico,
    generar_instancia_euclidiana,
    tsp_2approx,
    tsp_fuerza_bruta,
    verificar_desigualdad_triangular,
)
from vertex_cover import (
    es_cobertura_valida,
    generar_caso_ajustado_matching,
    generar_contraejemplo_greedy_grado,
    generar_grafo_erdos_renyi,
    vertex_cover_2approx,
    vertex_cover_fuerza_bruta,
    vertex_cover_greedy_grado,
)


def titulo(texto: str) -> None:
    linea = "=" * 72
    print(f"\n{linea}\n  {texto}\n{linea}")


def demo_vertex_cover() -> None:
    titulo("1. VERTEX COVER: 2-APROXIMACION vs FUERZA BRUTA")
    # Mismo grafo de 6 nodos de la diapositiva interactiva: A=0..F=5
    nombres = ["A", "B", "C", "D", "E", "F"]
    aristas = [(1, 2), (0, 1), (0, 2), (1, 3), (1, 4), (2, 3), (4, 5)]

    c_apx, matching = vertex_cover_2approx(6, aristas)
    c_opt = vertex_cover_fuerza_bruta(6, aristas)

    print(f"Grafo de ejemplo: 6 vertices, {len(aristas)} aristas")
    print("  Matching maximal A elegido:", [(nombres[u], nombres[v]) for u, v in matching])
    print("  Cobertura 2-aprox C       :", sorted(nombres[v] for v in c_apx), f"(|C| = {len(c_apx)})")
    print("  Cobertura optima C*       :", sorted(nombres[v] for v in c_opt), f"(|C*| = {len(c_opt)})")
    print(
        f"  Verificacion formal       : |C| = 2|A| = {2*len(matching)} <= 2|C*| = {2*len(c_opt)} "
        f"| razon = {len(c_apx)/len(c_opt):.3f} <= 2.0"
    )

    # Contraste de tiempo en vivo con n=18
    rng = random.Random(42)
    n_vivo = 18
    aristas_vivo = generar_grafo_erdos_renyi(n_vivo, 0.35, rng)
    t0 = time.perf_counter()
    opt_v = vertex_cover_fuerza_bruta(n_vivo, aristas_vivo)
    t1 = time.perf_counter()
    apx_v, _ = vertex_cover_2approx(n_vivo, aristas_vivo)
    t2 = time.perf_counter()
    assert es_cobertura_valida(opt_v, aristas_vivo) and es_cobertura_valida(apx_v, aristas_vivo)
    print(f"\nPrueba en vivo en grafo aleatorio G({n_vivo}, 0.35) con {len(aristas_vivo)} aristas:")
    print(f"  Fuerza bruta   : |C*| = {len(opt_v):2d} | tiempo = {(t1-t0)*1000:8.3f} ms")
    print(f"  2-Aproximacion : |C|  = {len(apx_v):2d} | tiempo = {(t2-t1)*1000:8.5f} ms")
    print(f"  Razon obtenida : {len(apx_v)/len(opt_v):.3f} <= 2.0 | Aceleracion: {(t1-t0)/(t2-t1):.0f}x")


def demo_tsp_metrico() -> None:
    titulo("2. TSP METRICO: MST + PREORDEN vs FUERZA BRUTA")
    rng = random.Random(142)
    n_vivo = 10
    _, dist = generar_instancia_euclidiana(n_vivo, rng, escala=100.0)
    cumple_dt = verificar_desigualdad_triangular(dist)

    t0 = time.perf_counter()
    tour_opt, c_opt = tsp_fuerza_bruta(dist)
    t1 = time.perf_counter()
    res = tsp_2approx(dist, raiz=0)
    t2 = time.perf_counter()

    c_apx = float(res["costo_tour"])
    c_mst = float(res["costo_mst"])
    c_doble = float(res["costo_doble_arbol"])

    print(f"Instancia euclidiana 2D con n = {n_vivo} ciudades (desigualdad triangular = {cumple_dt}):")
    print(f"  Tour optimo H* : {tour_opt} -> {tour_opt[0]} | c(H*) = {c_opt:.2f}")
    print(f"  Tour 2-aprox H : {res['tour']} -> {res['tour'][0]} | c(H)  = {c_apx:.2f}")
    print(
        f"  Cadena probada : c(T)={c_mst:.2f} <= c(H*)={c_opt:.2f} <= c(H)={c_apx:.2f} "
        f"<= 2c(T)={c_doble:.2f} <= 2c(H*)={2*c_opt:.2f}"
    )
    print(f"  Razon obtenida : {c_apx/c_opt:.4f} <= 2.0")
    print(
        f"  Tiempos        : Fuerza bruta = {(t1-t0)*1000:.2f} ms | "
        f"2-Aprox = {(t2-t1)*1000:.4f} ms | Aceleracion: {(t1-t0)/(t2-t1):.0f}x"
    )


def demo_casos_limite() -> None:
    titulo("3. CASOS AJUSTADOS (COTA = 2) Y CONTRAEJEMPLOS")

    # VC matching -> razon exacta 2.0
    n_m, aristas_m, opt_m = generar_caso_ajustado_matching(6)
    apx_m, _ = vertex_cover_2approx(n_m, aristas_m)
    print(
        f"  [VC Caso Ajustado 6*K2]      n={n_m:2d} | |C*|={opt_m}, |C|={len(apx_m)} -> "
        f"razon = {len(apx_m)/opt_m:.3f} (cota exacta)"
    )

    # VC greedy por grado -> supera 2.0
    n_g, aristas_g, cota_g = generar_contraejemplo_greedy_grado(30)
    c_greedy = vertex_cover_greedy_grado(n_g, aristas_g)
    c_2apx, _ = vertex_cover_2approx(n_g, aristas_g)
    print(
        f"  [VC Greedy de Mayor Grado]   k=30, n={n_g} | Greedy={len(c_greedy)} (>={len(c_greedy)/cota_g:.2f}x > 2!) "
        f"vs 2-Aprox={len(c_2apx)} (<={len(c_2apx)/cota_g:.2f}x)"
    )

    # TSP caso ajustado -> razon -> 2.0
    dist_t, opt_t, _ = generar_caso_ajustado_tsp_metrico(50, eps=0.001)
    res_t = tsp_2approx(dist_t)
    c_t = float(res_t["costo_tour"])
    print(
        f"  [TSP Metrico Caso Ajustado]  n=50 | c(H*)={opt_t:.2f}, c(H)={c_t:.2f} -> "
        f"razon = {c_t/opt_t:.4f} (converge a 2.0)"
    )

    # TSP no metrico -> rompe cota 2
    dist_nm = generar_contraejemplo_no_metrico(1000.0)
    _, opt_nm = tsp_fuerza_bruta(dist_nm)
    res_nm = tsp_2approx(dist_nm)
    c_nm = float(res_nm["costo_tour"])
    print(
        f"  [TSP SIN Desig. Triangular]  n=4, M=1000 | c(H*)={opt_nm:.2f}, c(H)={c_nm:.2f} -> "
        f"razon = {c_nm/opt_nm:.2f}x (VIOLA cota 2)"
    )


if __name__ == "__main__":
    demo_vertex_cover()
    demo_tsp_metrico()
    demo_casos_limite()
    print()
