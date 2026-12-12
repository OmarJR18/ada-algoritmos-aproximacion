"""
Suite experimental reproducible para:
  - Vertex Cover: 2-aproximacion O(V + E) vs Fuerza Bruta O(2^n * E)
  - TSP Metrico:  2-aproximacion MST+preorden O(V^2) vs Fuerza Bruta O((n-1)!/2)
  - Casos ajustados (tight examples) y contraejemplos teoricos
  - Escalabilidad polinomial de las 2-aproximaciones para n grande

Exporta resultados reales en resultados/resultados.json y tablas CSV.
"""

from __future__ import annotations

import csv
import json
import os
import platform
import random
import statistics
import time
from pathlib import Path
from typing import Any, Dict, List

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
    generar_caso_ajustado_estrella,
    generar_caso_ajustado_matching,
    generar_contraejemplo_greedy_grado,
    generar_grafo_erdos_renyi,
    generar_grafo_sparse,
    vertex_cover_2approx,
    vertex_cover_fuerza_bruta,
    vertex_cover_greedy_grado,
)

BASE_DIR = Path(__file__).resolve().parent
RES_DIR = BASE_DIR / "resultados"


def medir_vc_pequeno(seed: int = 42) -> List[Dict[str, Any]]:
    """Experimento 1: Vertex Cover fuerza bruta vs 2-aprox en grafos aleatorios G(n, 0.35)."""
    rng = random.Random(seed)
    config = [
        (4, 30),
        (6, 30),
        (8, 30),
        (10, 30),
        (12, 25),
        (14, 20),
        (16, 15),
        (18, 10),
        (20, 5),
    ]
    p_arista = 0.35
    filas: List[Dict[str, Any]] = []

    print("=== Experimento 1: Vertex Cover (instancias pequenas G(n, 0.35)) ===")
    for n, ensayos in config:
        razones: List[float] = []
        optimos: List[int] = []
        aproxs: List[int] = []
        tiempos_fb_ms: List[float] = []
        tiempos_apx_ms: List[float] = []
        aristas_counts: List[int] = []

        for _ in range(ensayos):
            aristas = generar_grafo_erdos_renyi(n, p_arista, rng)
            aristas_counts.append(len(aristas))

            t0 = time.perf_counter()
            c_opt = vertex_cover_fuerza_bruta(n, aristas)
            t1 = time.perf_counter()
            c_apx, matching = vertex_cover_2approx(n, aristas)
            t2 = time.perf_counter()

            # Validaciones formales en cada ensayo
            assert es_cobertura_valida(c_opt, aristas), "C* no cubre todas las aristas"
            assert es_cobertura_valida(c_apx, aristas), "C no cubre todas las aristas"
            assert len(c_apx) == 2 * len(matching)
            assert len(c_opt) >= len(matching)
            razon = len(c_apx) / len(c_opt)
            assert 1.0 - 1e-12 <= razon <= 2.0 + 1e-12, f"Razon fuera de [1, 2]: {razon}"

            optimos.append(len(c_opt))
            aproxs.append(len(c_apx))
            razones.append(razon)
            tiempos_fb_ms.append((t1 - t0) * 1000.0)
            tiempos_apx_ms.append((t2 - t1) * 1000.0)

        fila = {
            "n": n,
            "ensayos": ensayos,
            "p": p_arista,
            "aristas_media": round(statistics.mean(aristas_counts), 2),
            "opt_media": round(statistics.mean(optimos), 3),
            "apx_media": round(statistics.mean(aproxs), 3),
            "razon_media": round(statistics.mean(razones), 4),
            "razon_min": round(min(razones), 4),
            "razon_max": round(max(razones), 4),
            "razon_std": round(statistics.stdev(razones), 4) if len(razones) > 1 else 0.0,
            "tiempo_fb_ms": round(statistics.mean(tiempos_fb_ms), 4),
            "tiempo_apx_ms": round(statistics.mean(tiempos_apx_ms), 5),
        }
        filas.append(fila)
        print(
            f"  n={n:2d} ({ensayos:2d} inst) | |E|~{fila['aristas_media']:5.1f} | "
            f"razon media={fila['razon_media']:.3f} (max={fila['razon_max']:.3f}) | "
            f"FB={fila['tiempo_fb_ms']:8.3f} ms | 2-apx={fila['tiempo_apx_ms']:.5f} ms"
        )
    return filas


def medir_tsp_pequeno(seed: int = 142) -> List[Dict[str, Any]]:
    """Experimento 2: TSP metrico euclidiano 2D (fuerza bruta vs 2-aprox MST+preorden)."""
    rng = random.Random(seed)
    config = [
        (4, 30),
        (5, 30),
        (6, 30),
        (7, 30),
        (8, 25),
        (9, 20),
        (10, 8),
        (11, 3),
    ]
    filas: List[Dict[str, Any]] = []

    print("\n=== Experimento 2: TSP Metrico Euclidiano 2D (instancias pequenas) ===")
    for n, ensayos in config:
        razones: List[float] = []
        optimos: List[float] = []
        aproxs: List[float] = []
        msts: List[float] = []
        tiempos_fb_ms: List[float] = []
        tiempos_apx_ms: List[float] = []

        for _ in range(ensayos):
            _, dist = generar_instancia_euclidiana(n, rng, escala=100.0)
            assert verificar_desigualdad_triangular(dist)

            t0 = time.perf_counter()
            _, c_opt = tsp_fuerza_bruta(dist)
            t1 = time.perf_counter()
            res = tsp_2approx(dist, raiz=0)
            t2 = time.perf_counter()

            c_apx = float(res["costo_tour"])
            c_mst = float(res["costo_mst"])
            # Verificar cadena de desigualdades c(T) <= c(H*) <= c(H) <= 2c(T) <= 2c(H*)
            assert c_mst <= c_opt + 1e-8
            assert c_opt <= c_apx + 1e-8
            assert c_apx <= 2.0 * c_mst + 1e-8
            razon = c_apx / c_opt
            assert 1.0 - 1e-9 <= razon <= 2.0 + 1e-9

            optimos.append(c_opt)
            aproxs.append(c_apx)
            msts.append(c_mst)
            razones.append(razon)
            tiempos_fb_ms.append((t1 - t0) * 1000.0)
            tiempos_apx_ms.append((t2 - t1) * 1000.0)

        fila = {
            "n": n,
            "ensayos": ensayos,
            "mst_media": round(statistics.mean(msts), 2),
            "opt_media": round(statistics.mean(optimos), 2),
            "apx_media": round(statistics.mean(aproxs), 2),
            "razon_media": round(statistics.mean(razones), 4),
            "razon_min": round(min(razones), 4),
            "razon_max": round(max(razones), 4),
            "razon_std": round(statistics.stdev(razones), 4) if len(razones) > 1 else 0.0,
            "tiempo_fb_ms": round(statistics.mean(tiempos_fb_ms), 4),
            "tiempo_apx_ms": round(statistics.mean(tiempos_apx_ms), 5),
        }
        filas.append(fila)
        print(
            f"  n={n:2d} ({ensayos:2d} inst) | c(H*)~{fila['opt_media']:6.1f} | "
            f"razon media={fila['razon_media']:.3f} (max={fila['razon_max']:.3f}) | "
            f"FB={fila['tiempo_fb_ms']:9.3f} ms | 2-apx={fila['tiempo_apx_ms']:.5f} ms"
        )
    return filas


def medir_casos_limite() -> Dict[str, Any]:
    """Experimento 3: Casos ajustados (razon -> 2) y contraejemplos teoricos."""
    print("\n=== Experimento 3: Casos ajustados (tight) y contraejemplos ===")

    # 3a. Vertex Cover: matching k*K2 y estrella K_{1, m} -> razon = 2.000 exacta
    vc_tight: List[Dict[str, Any]] = []
    for k in [2, 3, 4, 5, 6, 8]:
        n, aristas, opt_teo = generar_caso_ajustado_matching(k)
        c_apx, _ = vertex_cover_2approx(n, aristas)
        if n <= 12:
            c_opt = vertex_cover_fuerza_bruta(n, aristas)
            assert len(c_opt) == opt_teo
        vc_tight.append({
            "tipo": "Matching k*K2",
            "n": n,
            "opt": opt_teo,
            "apx": len(c_apx),
            "razon": round(len(c_apx) / opt_teo, 4),
        })

    vc_estrella: List[Dict[str, Any]] = []
    for hojas in [3, 5, 7, 9, 15]:
        n, aristas, opt_teo = generar_caso_ajustado_estrella(hojas)
        c_apx, _ = vertex_cover_2approx(n, aristas)
        if n <= 12:
            c_opt = vertex_cover_fuerza_bruta(n, aristas)
            assert len(c_opt) == opt_teo
        vc_estrella.append({
            "tipo": "Estrella K_{1,n-1}",
            "n": n,
            "opt": opt_teo,
            "apx": len(c_apx),
            "razon": round(len(c_apx) / opt_teo, 4),
        })

    # 3b. Vertex Cover: Contraejemplo de heuristica greedy de mayor grado (> 2)
    vc_greedy_fail: List[Dict[str, Any]] = []
    for k in [12, 20, 30, 50]:
        n, aristas, cota_opt = generar_contraejemplo_greedy_grado(k)
        c_greedy = vertex_cover_greedy_grado(n, aristas)
        c_2apx, _ = vertex_cover_2approx(n, aristas)
        assert es_cobertura_valida(c_greedy, aristas)
        assert es_cobertura_valida(c_2apx, aristas)
        vc_greedy_fail.append({
            "k": k,
            "n": n,
            "aristas": len(aristas),
            "opt_max": cota_opt,
            "greedy_tam": len(c_greedy),
            "greedy_razon_min": round(len(c_greedy) / cota_opt, 3),
            "apx2_tam": len(c_2apx),
            "apx2_razon_min": round(len(c_2apx) / cota_opt, 3),
        })
        print(
            f"  [VC Greedy vs 2-Aprox] k={k:2d}, n={n:3d} | "
            f"Greedy={len(c_greedy):3d} (>={len(c_greedy)/cota_opt:.2f}x) vs "
            f"2-Aprox={len(c_2apx):3d} (<={len(c_2apx)/cota_opt:.2f}x)"
        )

    # 3c. TSP Metrico: caso ajustado (2n - 2) / (n + (n-2)e) -> 2
    tsp_tight: List[Dict[str, Any]] = []
    for n in [5, 6, 8, 10, 15, 25, 50, 100]:
        dist, opt_teo, _ = generar_caso_ajustado_tsp_metrico(n, eps=0.001)
        if n <= 25:
            assert verificar_desigualdad_triangular(dist)
        if n <= 10:
            _, opt_fb = tsp_fuerza_bruta(dist)
            assert abs(opt_fb - opt_teo) < 1e-8
            verificado_fb = True
        else:
            verificado_fb = False
        res = tsp_2approx(dist, raiz=0)
        c_apx = float(res["costo_tour"])
        razon = c_apx / opt_teo
        assert razon < 2.0
        tsp_tight.append({
            "n": n,
            "opt": round(opt_teo, 4),
            "apx": round(c_apx, 4),
            "razon": round(razon, 4),
            "teorico_sin_eps": round(2.0 - 2.0 / n, 4),
            "verificado_fb": verificado_fb,
        })
        print(
            f"  [TSP Tight] n={n:3d} | c(H*)={opt_teo:7.3f}, c(H)={c_apx:7.3f} | "
            f"razon={razon:.4f} (FB={verificado_fb})"
        )

    # 3d. TSP No Metrico: violacion de desigualdad triangular -> razon arbitraria
    tsp_no_metrico: List[Dict[str, Any]] = []
    for M in [10.0, 100.0, 1000.0]:
        dist_nm = generar_contraejemplo_no_metrico(M)
        assert not verificar_desigualdad_triangular(dist_nm)
        _, c_opt = tsp_fuerza_bruta(dist_nm)
        res = tsp_2approx(dist_nm, raiz=0)
        c_apx = float(res["costo_tour"])
        tsp_no_metrico.append({
            "M": M,
            "opt": round(c_opt, 2),
            "apx": round(c_apx, 2),
            "razon": round(c_apx / c_opt, 2),
        })
        print(
            f"  [TSP No Metrico] M={M:6.0f} | c(H*)={c_opt:.2f}, c(H)={c_apx:.2f} | "
            f"razon={c_apx/c_opt:.2f}x"
        )

    return {
        "vc_matching": vc_tight,
        "vc_estrella": vc_estrella,
        "vc_greedy_contraejemplo": vc_greedy_fail,
        "tsp_tight": tsp_tight,
        "tsp_no_metrico": tsp_no_metrico,
    }


def medir_escalabilidad(seed: int = 999) -> Dict[str, List[Dict[str, Any]]]:
    """Experimento 4: Escalabilidad polinomial de las 2-aproximaciones para n grande."""
    rng = random.Random(seed)
    print("\n=== Experimento 4: Escalabilidad polinomial (n grande) ===")

    vc_escala: List[Dict[str, Any]] = []
    for n in [50, 100, 250, 500, 1000, 2000, 4000]:
        tiempos: List[float] = []
        tamanos: List[int] = []
        aristas_n = 0
        for _ in range(5):
            aristas = generar_grafo_sparse(n, grado_promedio=8.0, rng=rng)
            aristas_n = len(aristas)
            t0 = time.perf_counter()
            c_apx, _ = vertex_cover_2approx(n, aristas)
            t1 = time.perf_counter()
            assert es_cobertura_valida(c_apx, aristas)
            tiempos.append((t1 - t0) * 1000.0)
            tamanos.append(len(c_apx))
        fila = {
            "n": n,
            "aristas": aristas_n,
            "cobertura_media": round(statistics.mean(tamanos), 1),
            "tiempo_ms": round(statistics.mean(tiempos), 4),
        }
        vc_escala.append(fila)
        print(f"  [VC Escala]  n={n:4d}, |E|={aristas_n:5d} | tiempo={fila['tiempo_ms']:7.4f} ms")

    tsp_escala: List[Dict[str, Any]] = []
    for n in [50, 100, 200, 400, 600, 800, 1000]:
        tiempos = []
        costos = []
        msts = []
        reps = 5 if n <= 400 else 3
        for _ in range(reps):
            _, dist = generar_instancia_euclidiana(n, rng, escala=1000.0)
            t0 = time.perf_counter()
            res = tsp_2approx(dist, raiz=0)
            t1 = time.perf_counter()
            tiempos.append((t1 - t0) * 1000.0)
            costos.append(float(res["costo_tour"]))
            msts.append(float(res["costo_mst"]))
        fila = {
            "n": n,
            "mst_media": round(statistics.mean(msts), 2),
            "tour_media": round(statistics.mean(costos), 2),
            "razon_vs_mst": round(statistics.mean(costos) / statistics.mean(msts), 4),
            "tiempo_ms": round(statistics.mean(tiempos), 3),
        }
        tsp_escala.append(fila)
        print(
            f"  [TSP Escala] n={n:4d} | c(H)/c(T)={fila['razon_vs_mst']:.3f} (cota <= 2) | "
            f"tiempo={fila['tiempo_ms']:7.3f} ms"
        )

    return {"vc": vc_escala, "tsp": tsp_escala}


def guardar_csv(ruta: Path, filas: List[Dict[str, Any]]) -> None:
    if not filas:
        return
    with ruta.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        writer.writerows(filas)


def main() -> None:
    RES_DIR.mkdir(parents=True, exist_ok=True)
    inicio_total = time.perf_counter()

    vc_pequeno = medir_vc_pequeno(seed=42)
    tsp_pequeno = medir_tsp_pequeno(seed=142)
    casos_limite = medir_casos_limite()
    escalabilidad = medir_escalabilidad(seed=999)

    duracion_s = round(time.perf_counter() - inicio_total, 2)

    datos = {
        "meta": {
            "python": platform.python_version(),
            "sistema": f"{platform.system()} {platform.machine()}",
            "cpu_count": os.cpu_count(),
            "semillas": {"vc": 42, "tsp": 142, "escalabilidad": 999},
            "duracion_total_s": duracion_s,
        },
        "vc_pequeno": vc_pequeno,
        "tsp_pequeno": tsp_pequeno,
        "casos_limite": casos_limite,
        "escalabilidad": escalabilidad,
    }

    with (RES_DIR / "resultados.json").open("w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

    guardar_csv(RES_DIR / "vc_pequeno.csv", vc_pequeno)
    guardar_csv(RES_DIR / "tsp_pequeno.csv", tsp_pequeno)
    guardar_csv(RES_DIR / "vc_escalabilidad.csv", escalabilidad["vc"])
    guardar_csv(RES_DIR / "tsp_escalabilidad.csv", escalabilidad["tsp"])
    guardar_csv(RES_DIR / "tsp_tight.csv", casos_limite["tsp_tight"])

    print(f"\nListo en {duracion_s} s. Resultados guardados en: {RES_DIR}")


if __name__ == "__main__":
    main()
