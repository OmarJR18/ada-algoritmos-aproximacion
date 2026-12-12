"""
Experimentos reproducibles en instancias pequeñas:
  - Vertex Cover: 2-aproximación vs fuerza bruta (n = 4..16)
  - TSP Métrico:  2-aproximación (MST + preorden) vs fuerza bruta (n = 4..10)

Mide la razón obtenida (aproximación / óptimo) y los tiempos de ejecución (ms),
y guarda los resultados reales en resultados/resultados.json y CSVs.
"""

from __future__ import annotations

import csv
import json
import random
import statistics
import time
from pathlib import Path
from typing import Any, Dict, List

from tsp_metrico import generar_ciudades, tsp_2approx, tsp_fuerza_bruta
from vertex_cover import (
    es_cobertura_valida,
    generar_grafo_aleatorio,
    vertex_cover_2approx,
    vertex_cover_fuerza_bruta,
)

BASE_DIR = Path(__file__).resolve().parent
RES_DIR = BASE_DIR / "resultados"


def experimentar_vertex_cover(seed: int = 42) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    config = [
        (4, 25),
        (6, 25),
        (8, 25),
        (10, 25),
        (12, 20),
        (14, 15),
        (16, 10),
        (18, 6),
    ]
    p_arista = 0.35
    filas: List[Dict[str, Any]] = []

    print("=== Vertex Cover: 2-Aproximación vs Fuerza Bruta ===")
    for n, ensayos in config:
        razones, optimos, aproxs, t_fb, t_apx = [], [], [], [], []
        for _ in range(ensayos):
            aristas = generar_grafo_aleatorio(n, p_arista, rng)

            t0 = time.perf_counter()
            c_opt = vertex_cover_fuerza_bruta(n, aristas)
            t1 = time.perf_counter()
            c_apx, _ = vertex_cover_2approx(n, aristas)
            t2 = time.perf_counter()

            assert es_cobertura_valida(c_opt, aristas)
            assert es_cobertura_valida(c_apx, aristas)
            razon = len(c_apx) / len(c_opt)
            assert 1.0 - 1e-12 <= razon <= 2.0 + 1e-12

            optimos.append(len(c_opt))
            aproxs.append(len(c_apx))
            razones.append(razon)
            t_fb.append((t1 - t0) * 1000.0)
            t_apx.append((t2 - t1) * 1000.0)

        fila = {
            "n": n,
            "ensayos": ensayos,
            "opt_media": round(statistics.mean(optimos), 2),
            "apx_media": round(statistics.mean(aproxs), 2),
            "razon_media": round(statistics.mean(razones), 3),
            "razon_max": round(max(razones), 3),
            "tiempo_fb_ms": round(statistics.mean(t_fb), 3),
            "tiempo_apx_ms": round(statistics.mean(t_apx), 4),
        }
        filas.append(fila)
        print(
            f"  n={n:2d} ({ensayos:2d} inst) | razón media={fila['razon_media']:.3f} "
            f"(máx={fila['razon_max']:.3f}) | FB={fila['tiempo_fb_ms']:8.3f} ms | "
            f"2-apx={fila['tiempo_apx_ms']:.4f} ms"
        )
    return filas


def experimentar_tsp(seed: int = 142) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    config = [
        (4, 25),
        (5, 25),
        (6, 25),
        (7, 25),
        (8, 20),
        (9, 10),
        (10, 5),
    ]
    filas: List[Dict[str, Any]] = []

    print("\n=== TSP Métrico: 2-Aproximación (MST+preorden) vs Fuerza Bruta ===")
    for n, ensayos in config:
        razones, optimos, aproxs, t_fb, t_apx = [], [], [], [], []
        for _ in range(ensayos):
            _, dist = generar_ciudades(n, rng, escala=100.0)

            t0 = time.perf_counter()
            _, c_opt = tsp_fuerza_bruta(dist)
            t1 = time.perf_counter()
            _, c_apx, c_mst = tsp_2approx(dist, raiz=0)
            t2 = time.perf_counter()

            assert c_mst <= c_opt + 1e-8
            razon = c_apx / c_opt
            assert 1.0 - 1e-9 <= razon <= 2.0 + 1e-9

            optimos.append(c_opt)
            aproxs.append(c_apx)
            razones.append(razon)
            t_fb.append((t1 - t0) * 1000.0)
            t_apx.append((t2 - t1) * 1000.0)

        fila = {
            "n": n,
            "ensayos": ensayos,
            "opt_media": round(statistics.mean(optimos), 1),
            "apx_media": round(statistics.mean(aproxs), 1),
            "razon_media": round(statistics.mean(razones), 3),
            "razon_max": round(max(razones), 3),
            "tiempo_fb_ms": round(statistics.mean(t_fb), 3),
            "tiempo_apx_ms": round(statistics.mean(t_apx), 4),
        }
        filas.append(fila)
        print(
            f"  n={n:2d} ({ensayos:2d} inst) | razón media={fila['razon_media']:.3f} "
            f"(máx={fila['razon_max']:.3f}) | FB={fila['tiempo_fb_ms']:8.3f} ms | "
            f"2-apx={fila['tiempo_apx_ms']:.4f} ms"
        )
    return filas


def guardar_csv(ruta: Path, filas: List[Dict[str, Any]]) -> None:
    with ruta.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        writer.writerows(filas)


def main() -> None:
    RES_DIR.mkdir(parents=True, exist_ok=True)
    t_inicio = time.perf_counter()

    vc = experimentar_vertex_cover(seed=42)
    tsp = experimentar_tsp(seed=142)
    duracion = round(time.perf_counter() - t_inicio, 2)

    datos = {
        "meta": {"semillas": {"vc": 42, "tsp": 142}, "duracion_s": duracion},
        "vc": vc,
        "tsp": tsp,
    }
    (RES_DIR / "resultados.json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    guardar_csv(RES_DIR / "vc_resultados.csv", vc)
    guardar_csv(RES_DIR / "tsp_resultados.csv", tsp)
    print(f"\nListo en {duracion} s. Resultados guardados en {RES_DIR}")


if __name__ == "__main__":
    main()
