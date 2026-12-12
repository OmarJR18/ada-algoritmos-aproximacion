"""
Generador de graficas vectoriales SVG en Python puro (sin dependencias externas)
a partir de los resultados experimentales reales en resultados/resultados.json.

Produce 4 graficas en graficas/:
  1. razon_vs_n.svg               - Razon obtenida (media y max) vs n + cota rho = 2
  2. tiempo_vs_n.svg              - Tiempo (ms, escala log) vs n: Fuerza bruta vs 2-aprox
  3. escalabilidad_polinomial.svg - Tiempo polinomial en n grande (VC O(V+E), TSP O(V^2))
  4. casos_ajustados.svg          - Casos ajustados hacia rho = 2 y contraejemplo greedy
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent
RES_FILE = BASE_DIR / "resultados" / "resultados.json"
OUT_DIR = BASE_DIR / "graficas"

# Paleta coherente con aproximacion_P_NP.html
COBALT = "#0A369D"
DARK = "#072670"
INK = "#111827"
MUTED = "#4B5563"
GRID = "#E5E7EB"
ACCENT = "#FF4D00"
TEAL = "#0D9488"
AMBER = "#D97706"
BG = "#FFFFFF"


def esc(texto: str) -> str:
    return (
        texto.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def svg_wrap(width: int, height: int, body: str, bg: str = BG) -> str:
    return (
        f'<svg class="exp-chart" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img">\n'
        f'<style>'
        f'.exp-chart text{{font-family:Consolas,Menlo,Monaco,monospace;fill:{INK}}}'
        f'.exp-chart .title{{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;font-weight:800;font-size:15px}}'
        f'.exp-chart .sub{{font-size:11px;fill:{MUTED}}}'
        f'.exp-chart .tick{{font-size:10.5px;fill:{MUTED}}}'
        f'.exp-chart .axis-lbl{{font-size:11px;font-weight:700;fill:{INK}}}'
        f'.exp-chart .val{{font-size:10px;font-weight:700}}'
        f'.exp-chart .leg{{font-size:11px;font-weight:700}}'
        f'</style>\n'
        f'<rect width="{width}" height="{height}" fill="{bg}"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def mapa_lineal(val: float, vmin: float, vmax: float, p0: float, p1: float) -> float:
    if vmax == vmin:
        return (p0 + p1) / 2.0
    return p0 + (val - vmin) / (vmax - vmin) * (p1 - p0)


def generar_razon_vs_n(datos: Dict[str, Any]) -> str:
    """Grafica 1: Dos paneles lado a lado para razon obtenida vs n (VC y TSP)."""
    W, H = 960, 420
    vc = datos["vc_pequeno"]
    tsp = datos["tsp_pequeno"]

    def panel(
        filas: List[Dict[str, Any]],
        ox: float,
        pw: float,
        titulo: str,
        subtitulo: str,
        color_linea: str,
        color_banda: str,
    ) -> str:
        ml, mr, mt, mb = 56, 22, 62, 54
        x0, x1 = ox + ml, ox + pw - mr
        y0, y1 = mt, H - mb  # y0 arriba, y1 abajo
        ymin, ymax = 0.95, 2.15

        ns = [f["n"] for f in filas]
        nmin, nmax = min(ns), max(ns)

        def sx(nv: float) -> float:
            return mapa_lineal(nv, nmin, nmax, x0 + 10, x1 - 10)

        def sy(rv: float) -> float:
            return mapa_lineal(rv, ymin, ymax, y1, y0)

        partes: List[str] = []
        partes.append(f'<text x="{ox + 16}" y="26" class="title">{esc(titulo)}</text>')
        partes.append(f'<text x="{ox + 16}" y="44" class="sub">{esc(subtitulo)}</text>')

        # Grilla horizontal
        for ytick in [1.0, 1.25, 1.5, 1.75, 2.0]:
            py = sy(ytick)
            stroke = "#FCA5A5" if abs(ytick - 2.0) < 1e-6 else GRID
            partes.append(
                f'<line x1="{x0:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" '
                f'stroke="{stroke}" stroke-width="1"/>'
            )
            lbl_color = ACCENT if abs(ytick - 2.0) < 1e-6 else MUTED
            fw = "700" if abs(ytick - 2.0) < 1e-6 else "400"
            partes.append(
                f'<text x="{x0 - 8:.1f}" y="{py + 3.5:.1f}" text-anchor="end" '
                f'class="tick" style="fill:{lbl_color};font-weight:{fw}">{ytick:.2f}</text>'
            )

        # Linea de optimo (1.0) y cota teorica (2.0)
        y_opt = sy(1.0)
        y_cota = sy(2.0)
        partes.append(
            f'<line x1="{x0:.1f}" y1="{y_opt:.1f}" x2="{x1:.1f}" y2="{y_opt:.1f}" '
            f'stroke="#9CA3AF" stroke-width="1.2" stroke-dasharray="3 3"/>'
        )
        partes.append(
            f'<line x1="{x0:.1f}" y1="{y_cota:.1f}" x2="{x1:.1f}" y2="{y_cota:.1f}" '
            f'stroke="{ACCENT}" stroke-width="2.4" stroke-dasharray="7 5"/>'
        )
        partes.append(
            f'<text x="{x1 - 4:.1f}" y="{y_cota - 7:.1f}" text-anchor="end" '
            f'class="val" style="fill:{ACCENT}">COTA TEORICA rho = 2.0</text>'
        )

        # Banda sombreada [min, max]
        poly_sup = [(sx(f["n"]), sy(f["razon_max"])) for f in filas]
        poly_inf = [(sx(f["n"]), sy(f["razon_min"])) for f in reversed(filas)]
        pts_poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in (poly_sup + poly_inf))
        partes.append(f'<polygon points="{pts_poly}" fill="{color_banda}" opacity="0.16"/>')

        # Curva maximo observado
        pts_max = " ".join(f"{sx(f['n']):.1f},{sy(f['razon_max']):.1f}" for f in filas)
        partes.append(
            f'<polyline fill="none" stroke="{color_linea}" stroke-width="1.6" '
            f'stroke-dasharray="4 3" opacity="0.8" points="{pts_max}"/>'
        )

        # Curva media
        pts_med = " ".join(f"{sx(f['n']):.1f},{sy(f['razon_media']):.1f}" for f in filas)
        partes.append(
            f'<polyline fill="none" stroke="{color_linea}" stroke-width="3" points="{pts_med}"/>'
        )

        # Puntos y ticks X
        for idx, f in enumerate(filas):
            px = sx(f["n"])
            py_m = sy(f["razon_media"])
            py_x = sy(f["razon_max"])
            partes.append(
                f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y1 + 5:.1f}" '
                f'stroke="{INK}" stroke-width="1.2"/>'
            )
            partes.append(
                f'<text x="{px:.1f}" y="{y1 + 19:.1f}" text-anchor="middle" class="tick">{f["n"]}</text>'
            )
            partes.append(f'<circle cx="{px:.1f}" cy="{py_x:.1f}" r="3" fill="{BG}" stroke="{color_linea}" stroke-width="1.5"/>')
            partes.append(f'<circle cx="{px:.1f}" cy="{py_m:.1f}" r="4.5" fill="{color_linea}"/>')
            # Etiquetar inicio, mitad y fin para no saturar
            if idx in (0, len(filas) // 2, len(filas) - 1):
                dy = 16 if f["razon_media"] > 1.55 else -9
                partes.append(
                    f'<text x="{px:.1f}" y="{py_m + dy:.1f}" text-anchor="middle" '
                    f'class="val" style="fill:{color_linea}">{f["razon_media"]:.2f}</text>'
                )

        # Ejes principales
        partes.append(
            f'<path d="M{x0:.1f} {y0:.1f} V{y1:.1f} H{x1:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        )
        partes.append(
            f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 12}" text-anchor="middle" class="axis-lbl">Numero de vertices / ciudades (n)</text>'
        )
        partes.append(
            f'<text x="{ox + 15}" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" class="axis-lbl" '
            f'transform="rotate(-90 {ox + 15} {(y0 + y1) / 2:.1f})">Razon = Aprox / Optimo</text>'
        )

        # Leyenda en zona libre segun los datos
        if color_linea == COBALT:
            lx, ly = x1 - 190, y1 - 40
        else:
            lx, ly = x0 + 14, y0 + 36
        partes.append(f'<rect x="{lx - 6}" y="{ly - 12}" width="184" height="42" fill="{BG}" fill-opacity="0.92" stroke="{GRID}"/>')
        partes.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 20}" y2="{ly}" stroke="{color_linea}" stroke-width="3"/>')
        partes.append(f'<circle cx="{lx + 10}" cy="{ly}" r="3.5" fill="{color_linea}"/>')
        partes.append(f'<text x="{lx + 26}" y="{ly + 4}" class="tick" style="fill:{INK}">Razon media</text>')
        partes.append(f'<line x1="{lx}" y1="{ly + 18}" x2="{lx + 20}" y2="{ly + 18}" stroke="{color_linea}" stroke-width="1.6" stroke-dasharray="4 3"/>')
        partes.append(f'<text x="{lx + 26}" y="{ly + 22}" class="tick" style="fill:{INK}">Maximo y banda [min,max]</text>')

        return "\n".join(partes)

    p1 = panel(
        vc, 0, 480,
        "A. Vertex Cover — G(n, 0.35)",
        "195 grafos aleatorios | max observado = 2.000",
        COBALT, COBALT,
    )
    p2 = panel(
        tsp, 480, 480,
        "B. TSP Metrico Euclidiano 2D",
        "176 instancias | max observado = 1.498",
        TEAL, TEAL,
    )
    sep = f'<line x1="480" y1="16" x2="480" y2="{H - 16}" stroke="{GRID}" stroke-width="1.2"/>'
    return svg_wrap(W, H, p1 + "\n" + sep + "\n" + p2)


def generar_tiempo_vs_n(datos: Dict[str, Any]) -> str:
    """Grafica 2: Tiempo de ejecucion (ms, escala log10) Fuerza bruta vs 2-aprox."""
    W, H = 960, 420
    vc = datos["vc_pequeno"]
    tsp = datos["tsp_pequeno"]

    def panel_log(
        filas: List[Dict[str, Any]],
        ox: float,
        pw: float,
        titulo: str,
        subtitulo: str,
        etiqueta_fb: str,
        etiqueta_apx: str,
        exp_min: int,
        exp_max: int,
    ) -> str:
        ml, mr, mt, mb = 66, 26, 62, 54
        x0, x1 = ox + ml, ox + pw - mr
        y0, y1 = mt, H - mb

        ns = [f["n"] for f in filas]
        nmin, nmax = min(ns), max(ns)

        def sx(nv: float) -> float:
            return mapa_lineal(nv, nmin, nmax, x0 + 10, x1 - 10)

        def sy(ms: float) -> float:
            lv = math.log10(max(ms, 10 ** exp_min))
            return mapa_lineal(lv, exp_min, exp_max, y1, y0)

        partes: List[str] = []
        partes.append(f'<text x="{ox + 16}" y="26" class="title">{esc(titulo)}</text>')
        partes.append(f'<text x="{ox + 16}" y="44" class="sub">{esc(subtitulo)}</text>')

        # Grilla logaritmica por decada
        for e in range(exp_min, exp_max + 1):
            py = sy(10 ** e)
            partes.append(
                f'<line x1="{x0:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" '
                f'stroke="{GRID}" stroke-width="1"/>'
            )
            if e >= 0:
                lbl = f"{10**e:,}" if e >= 3 else f"{10**e}"
            else:
                lbl = f"10^{e}"
            partes.append(
                f'<text x="{x0 - 8:.1f}" y="{py + 3.5:.1f}" text-anchor="end" class="tick">{lbl}</text>'
            )

        pts_fb = " ".join(f"{sx(f['n']):.1f},{sy(f['tiempo_fb_ms']):.1f}" for f in filas)
        pts_apx = " ".join(f"{sx(f['n']):.1f},{sy(f['tiempo_apx_ms']):.1f}" for f in filas)

        partes.append(f'<polyline fill="none" stroke="{ACCENT}" stroke-width="3.2" points="{pts_fb}"/>')
        partes.append(f'<polyline fill="none" stroke="{COBALT}" stroke-width="3.2" points="{pts_apx}"/>')

        for f in filas:
            px = sx(f["n"])
            py_fb = sy(f["tiempo_fb_ms"])
            py_apx = sy(f["tiempo_apx_ms"])
            partes.append(
                f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y1 + 5:.1f}" '
                f'stroke="{INK}" stroke-width="1.2"/>'
            )
            partes.append(
                f'<text x="{px:.1f}" y="{y1 + 19:.1f}" text-anchor="middle" class="tick">{f["n"]}</text>'
            )
            partes.append(f'<circle cx="{px:.1f}" cy="{py_fb:.1f}" r="4.2" fill="{ACCENT}"/>')
            partes.append(f'<rect x="{px - 3.5:.1f}" y="{py_apx - 3.5:.1f}" width="7" height="7" fill="{COBALT}"/>')

        # Anotacion de speedup en el ultimo n
        ult = filas[-1]
        px_u = sx(ult["n"])
        y_u_fb = sy(ult["tiempo_fb_ms"])
        y_u_apx = sy(ult["tiempo_apx_ms"])
        speedup = ult["tiempo_fb_ms"] / ult["tiempo_apx_ms"]
        partes.append(
            f'<line x1="{px_u:.1f}" y1="{y_u_fb + 8:.1f}" x2="{px_u:.1f}" y2="{y_u_apx - 8:.1f}" '
            f'stroke="{INK}" stroke-width="1.3" stroke-dasharray="3 3"/>'
        )
        ymid = (y_u_fb + y_u_apx) / 2.0
        partes.append(
            f'<rect x="{px_u - 108:.1f}" y="{ymid - 13:.1f}" width="102" height="24" rx="3" '
            f'fill="{INK}"/>'
        )
        partes.append(
            f'<text x="{px_u - 57:.1f}" y="{ymid + 3:.1f}" text-anchor="middle" '
            f'class="val" style="fill:#FFFFFF">{speedup:,.0f}x mas rapido</text>'
        )
        # Valores puntuales en el ultimo n
        partes.append(
            f'<text x="{px_u - 8:.1f}" y="{y_u_fb - 7:.1f}" text-anchor="end" '
            f'class="val" style="fill:{ACCENT}">{ult["tiempo_fb_ms"]:.1f} ms</text>'
        )
        partes.append(
            f'<text x="{px_u - 8:.1f}" y="{y_u_apx - 9:.1f}" text-anchor="end" '
            f'class="val" style="fill:{COBALT}">{ult["tiempo_apx_ms"]:.4f} ms</text>'
        )

        # Ejes
        partes.append(
            f'<path d="M{x0:.1f} {y0:.1f} V{y1:.1f} H{x1:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        )
        partes.append(
            f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 12}" text-anchor="middle" class="axis-lbl">Tamano de entrada (n)</text>'
        )
        partes.append(
            f'<text x="{ox + 16}" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" class="axis-lbl" '
            f'transform="rotate(-90 {ox + 16} {(y0 + y1) / 2:.1f})">Tiempo (ms, escala log10)</text>'
        )

        # Leyenda arriba izquierda
        lx, ly = x0 + 12, y0 + 14
        partes.append(f'<rect x="{lx - 6}" y="{ly - 10}" width="206" height="44" fill="{BG}" fill-opacity="0.92" stroke="{GRID}"/>')
        partes.append(f'<line x1="{lx}" y1="{ly + 2}" x2="{lx + 20}" y2="{ly + 2}" stroke="{ACCENT}" stroke-width="3"/>')
        partes.append(f'<circle cx="{lx + 10}" cy="{ly + 2}" r="3.5" fill="{ACCENT}"/>')
        partes.append(f'<text x="{lx + 26}" y="{ly + 6}" class="tick" style="fill:{INK}">{esc(etiqueta_fb)}</text>')
        partes.append(f'<line x1="{lx}" y1="{ly + 21}" x2="{lx + 20}" y2="{ly + 21}" stroke="{COBALT}" stroke-width="3"/>')
        partes.append(f'<rect x="{lx + 6.5}" y="{ly + 17.5}" width="7" height="7" fill="{COBALT}"/>')
        partes.append(f'<text x="{lx + 26}" y="{ly + 25}" class="tick" style="fill:{INK}">{esc(etiqueta_apx)}</text>')

        return "\n".join(partes)

    p1 = panel_log(
        vc, 0, 480,
        "A. Vertex Cover — Tiempo vs n",
        "Recta en escala log = crecimiento exponencial 2^n",
        "Fuerza bruta O(2^n * E)",
        "2-Aproximacion O(V + E)",
        -3, 3,
    )
    p2 = panel_log(
        tsp, 480, 480,
        "B. TSP Metrico — Tiempo vs n",
        "Curva concava en log = crecimiento factorial (n-1)!/2",
        "Fuerza bruta O((n-1)!/2)",
        "2-Aproximacion Prim O(V^2)",
        -3, 4,
    )
    sep = f'<line x1="480" y1="16" x2="480" y2="{H - 16}" stroke="{GRID}" stroke-width="1.2"/>'
    return svg_wrap(W, H, p1 + "\n" + sep + "\n" + p2)


def generar_escalabilidad(datos: Dict[str, Any]) -> str:
    """Grafica 3: Escalabilidad polinomial de las 2-aproximaciones para n grande."""
    W, H = 960, 400
    vc = datos["escalabilidad"]["vc"]
    tsp = datos["escalabilidad"]["tsp"]

    def panel_lin(
        filas: List[Dict[str, Any]],
        ox: float,
        pw: float,
        titulo: str,
        subtitulo: str,
        color: str,
        ymax_top: float,
        yticks: List[float],
        nota: str,
    ) -> str:
        ml, mr, mt, mb = 60, 26, 62, 54
        x0, x1 = ox + ml, ox + pw - mr
        y0, y1 = mt, H - mb

        ns = [f["n"] for f in filas]
        nmax = max(ns)

        def sx(nv: float) -> float:
            return mapa_lineal(nv, 0, nmax, x0 + 6, x1 - 12)

        def sy(tv: float) -> float:
            return mapa_lineal(tv, 0, ymax_top, y1, y0)

        partes: List[str] = []
        partes.append(f'<text x="{ox + 16}" y="26" class="title">{esc(titulo)}</text>')
        partes.append(f'<text x="{ox + 16}" y="44" class="sub">{esc(subtitulo)}</text>')

        for yt in yticks:
            py = sy(yt)
            partes.append(
                f'<line x1="{x0:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" '
                f'stroke="{GRID}" stroke-width="1"/>'
            )
            lbl = f"{yt:.2f}" if ymax_top <= 2 else f"{yt:.0f}"
            partes.append(
                f'<text x="{x0 - 8:.1f}" y="{py + 3.5:.1f}" text-anchor="end" class="tick">{lbl}</text>'
            )

        # Area sombreada bajo la curva
        pts = [(sx(f["n"]), sy(f["tiempo_ms"])) for f in filas]
        poly = f"{pts[0][0]:.1f},{y1:.1f} " + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" {pts[-1][0]:.1f},{y1:.1f}"
        partes.append(f'<polygon points="{poly}" fill="{color}" opacity="0.12"/>')
        partes.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="3.2" '
            f'points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>'
        )

        for idx, f in enumerate(filas):
            px, py = sx(f["n"]), sy(f["tiempo_ms"])
            partes.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{color}"/>')
            if idx in (4, 6):
                lbl = f'{f["tiempo_ms"]:.2f} ms' if ymax_top <= 2 else f'{f["tiempo_ms"]:.1f} ms'
                partes.append(
                    f'<text x="{px - 6:.1f}" y="{py - 10:.1f}" text-anchor="end" '
                    f'class="val" style="fill:{color}">{lbl}</text>'
                )

        # Ticks X limpios sin solapamiento
        xticks = [0, 1000, 2000, 3000, 4000] if nmax >= 4000 else [0, 200, 400, 600, 800, 1000]
        for xt in xticks:
            px = sx(xt)
            partes.append(
                f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y1 + 5:.1f}" '
                f'stroke="{INK}" stroke-width="1.2"/>'
            )
            partes.append(
                f'<text x="{px:.1f}" y="{y1 + 19:.1f}" text-anchor="middle" class="tick">{xt}</text>'
            )

        # Nota destacada
        partes.append(
            f'<rect x="{x0 + 12:.1f}" y="{y0 + 10:.1f}" width="248" height="28" rx="3" '
            f'fill="#F6F4EC" stroke="{color}" stroke-width="1.2"/>'
        )
        partes.append(
            f'<text x="{x0 + 20:.1f}" y="{y0 + 28:.1f}" class="val" style="fill:{INK}">{esc(nota)}</text>'
        )

        partes.append(
            f'<path d="M{x0:.1f} {y0:.1f} V{y1:.1f} H{x1:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        )
        partes.append(
            f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 12}" text-anchor="middle" class="axis-lbl">Tamano de entrada (n)</text>'
        )
        partes.append(
            f'<text x="{ox + 15}" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" class="axis-lbl" '
            f'transform="rotate(-90 {ox + 15} {(y0 + y1) / 2:.1f})">Tiempo (ms, escala lineal)</text>'
        )
        return "\n".join(partes)

    p1 = panel_lin(
        vc, 0, 480,
        "A. Vertex Cover 2-Aprox — Hasta n = 4,000",
        "Grafos dispersos (grado ~ 8): comportamiento lineal O(V + E)",
        COBALT, 1.2, [0.0, 0.3, 0.6, 0.9, 1.2],
        "n=4000, |E|=16000 -> solo 1.02 ms",
    )
    p2 = panel_lin(
        tsp, 480, 480,
        "B. TSP Metrico 2-Aprox — Hasta n = 1,000",
        "Prim + preorden: comportamiento cuadratico O(V^2)",
        TEAL, 130.0, [0, 30, 60, 90, 120],
        "n=1000: 117 ms | c(H)/c(T) = 1.56 <= 2",
    )
    sep = f'<line x1="480" y1="16" x2="480" y2="{H - 16}" stroke="{GRID}" stroke-width="1.2"/>'
    return svg_wrap(W, H, p1 + "\n" + sep + "\n" + p2)


def generar_casos_ajustados(datos: Dict[str, Any]) -> str:
    """Grafica 4: Convergencia al limite rho = 2 en TSP y contraejemplo Greedy en VC."""
    W, H = 960, 410
    tsp_t = datos["casos_limite"]["tsp_tight"]
    vc_g = datos["casos_limite"]["vc_greedy_contraejemplo"]
    tsp_avg = sum(f["razon_media"] for f in datos["tsp_pequeno"]) / len(datos["tsp_pequeno"])

    # Panel A: TSP caso ajustado (escala X por indice/n con convergencia a 2.0)
    ml, mr, mt, mb = 56, 24, 62, 54
    x0, x1 = ml, 480 - mr
    y0, y1 = mt, H - mb
    ymin, ymax = 1.0, 2.15

    def sy_a(rv: float) -> float:
        return mapa_lineal(rv, ymin, ymax, y1, y0)

    p1: List[str] = [
        '<text x="16" y="26" class="title">A. TSP Metrico: Caso Ajustado vs Promedio</text>',
        '<text x="16" y="44" class="sub">Familia metrica con razon (2n-2)/(n+(n-2)e) -> 2.0</text>',
    ]
    for yt in [1.0, 1.25, 1.5, 1.75, 2.0]:
        py = sy_a(yt)
        p1.append(f'<line x1="{x0:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" stroke="{GRID}" stroke-width="1"/>')
        lbl_c = ACCENT if abs(yt - 2.0) < 1e-6 else MUTED
        p1.append(f'<text x="{x0 - 8:.1f}" y="{py + 3.5:.1f}" text-anchor="end" class="tick" style="fill:{lbl_c}">{yt:.2f}</text>')

    y_cota = sy_a(2.0)
    p1.append(f'<line x1="{x0:.1f}" y1="{y_cota:.1f}" x2="{x1:.1f}" y2="{y_cota:.1f}" stroke="{ACCENT}" stroke-width="2.4" stroke-dasharray="7 5"/>')
    p1.append(f'<text x="{x1 - 4:.1f}" y="{y_cota - 7:.1f}" text-anchor="end" class="val" style="fill:{ACCENT}">COTA ASINTOTICA rho = 2.0</text>')

    # Linea promedio aleatorio
    y_avg = sy_a(tsp_avg)
    p1.append(f'<line x1="{x0:.1f}" y1="{y_avg:.1f}" x2="{x1:.1f}" y2="{y_avg:.1f}" stroke="{TEAL}" stroke-width="2" stroke-dasharray="5 4"/>')
    p1.append(f'<text x="{x1 - 4:.1f}" y="{y_avg - 6:.1f}" text-anchor="end" class="val" style="fill:{TEAL}">Promedio euclidiano aleatorio ({tsp_avg:.2f})</text>')

    # Puntos equidistantes por categoria de n para ver claramente n=5..100
    pts_t: List[Tuple[float, float]] = []
    for idx, f in enumerate(tsp_t):
        px = mapa_lineal(idx, 0, len(tsp_t) - 1, x0 + 18, x1 - 18)
        py = sy_a(f["razon"])
        pts_t.append((px, py))
        p1.append(f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y1 + 5:.1f}" stroke="{INK}" stroke-width="1.2"/>')
        p1.append(f'<text x="{px:.1f}" y="{y1 + 19:.1f}" text-anchor="middle" class="tick">{f["n"]}</text>')

    p1.append(f'<polyline fill="none" stroke="{COBALT}" stroke-width="3.2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts_t)}"/>')
    for idx, ((px, py), f) in enumerate(zip(pts_t, tsp_t)):
        p1.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{COBALT}"/>')
        if idx in (0, 3, 5, 7):
            p1.append(f'<text x="{px:.1f}" y="{py + 16:.1f}" text-anchor="middle" class="val" style="fill:{COBALT}">{f["razon"]:.3f}</text>')

    p1.append(f'<path d="M{x0:.1f} {y0:.1f} V{y1:.1f} H{x1:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    p1.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 12}" text-anchor="middle" class="axis-lbl">Numero de ciudades (n)</text>')
    p1.append(
        f'<text x="15" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" class="axis-lbl" '
        f'transform="rotate(-90 15 {(y0 + y1) / 2:.1f})">Razon = c(H) / c(H*)</text>'
    )

    # Panel B: Vertex Cover — 2-Aprox vs Greedy de Mayor Grado (barras agrupadas)
    ox = 480
    bx0, bx1 = ox + ml, ox + 480 - mr
    by0, by1 = mt, H - mb
    bmin, bmax = 0.0, 3.5

    def sy_b(rv: float) -> float:
        return mapa_lineal(rv, bmin, bmax, by1, by0)

    p2: List[str] = [
        f'<text x="{ox + 16}" y="26" class="title">B. Vertex Cover: 2-Aprox vs Greedy por Grado</text>',
        f'<text x="{ox + 16}" y="44" class="sub">Grafo bipartito adversario: greedy rompe rho = 2 (Omega(log n))</text>',
    ]
    for yt in [0.0, 1.0, 2.0, 3.0]:
        py = sy_b(yt)
        p2.append(f'<line x1="{bx0:.1f}" y1="{py:.1f}" x2="{bx1:.1f}" y2="{py:.1f}" stroke="{GRID}" stroke-width="1"/>')
        lbl_c = ACCENT if abs(yt - 2.0) < 1e-6 else MUTED
        fw = "700" if abs(yt - 2.0) < 1e-6 else "400"
        p2.append(f'<text x="{bx0 - 8:.1f}" y="{py + 3.5:.1f}" text-anchor="end" class="tick" style="fill:{lbl_c};font-weight:{fw}">{yt:.1f}x</text>')

    yb_cota = sy_b(2.0)
    p2.append(f'<line x1="{bx0:.1f}" y1="{yb_cota:.1f}" x2="{bx1:.1f}" y2="{yb_cota:.1f}" stroke="{ACCENT}" stroke-width="2.4" stroke-dasharray="7 5"/>')

    n_grp = len(vc_g)
    slot = (bx1 - bx0 - 24) / n_grp
    bw = slot * 0.34
    for idx, f in enumerate(vc_g):
        cx = bx0 + 12 + slot * (idx + 0.5)
        r_apx = f["apx2_razon_min"]
        r_grd = f["greedy_razon_min"]

        # Barra 2-aprox (izquierda)
        y_a = sy_b(r_apx)
        p2.append(f'<rect x="{cx - bw - 3:.1f}" y="{y_a:.1f}" width="{bw:.1f}" height="{by1 - y_a:.1f}" fill="{COBALT}"/>')
        p2.append(f'<text x="{cx - bw / 2 - 3:.1f}" y="{y_a - 5:.1f}" text-anchor="middle" class="val" style="fill:{COBALT}">{r_apx:.2f}x</text>')

        # Barra greedy grado (derecha)
        y_g = sy_b(r_grd)
        col_g = ACCENT if r_grd > 2.0 else AMBER
        p2.append(f'<rect x="{cx + 3:.1f}" y="{y_g:.1f}" width="{bw:.1f}" height="{by1 - y_g:.1f}" fill="{col_g}"/>')
        p2.append(f'<text x="{cx + bw / 2 + 3:.1f}" y="{y_g - 5:.1f}" text-anchor="middle" class="val" style="fill:{col_g}">{r_grd:.2f}x</text>')

        p2.append(f'<text x="{cx:.1f}" y="{by1 + 17:.1f}" text-anchor="middle" class="tick">k={f["k"]}</text>')
        p2.append(f'<text x="{cx:.1f}" y="{by1 + 30:.1f}" text-anchor="middle" class="tick" style="font-size:9px">(n={f["n"]})</text>')

    p2.append(f'<path d="M{bx0:.1f} {by0:.1f} V{by1:.1f} H{bx1:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    p2.append(f'<text x="{(bx0 + bx1) / 2:.1f}" y="{H - 8}" text-anchor="middle" class="axis-lbl">Instancia bipartita adversaria (optimo |C*| = k)</text>')
    p2.append(
        f'<text x="{ox + 15}" y="{(by0 + by1) / 2:.1f}" text-anchor="middle" class="axis-lbl" '
        f'transform="rotate(-90 {ox + 15} {(by0 + by1) / 2:.1f})">Razon = |C| / |C*|</text>'
    )

    # Leyenda arriba izquierda
    lx, ly = bx0 + 10, by0 + 12
    p2.append(f'<rect x="{lx - 6}" y="{ly - 10}" width="194" height="62" fill="{BG}" fill-opacity="0.92" stroke="{GRID}"/>')
    p2.append(f'<rect x="{lx}" y="{ly - 2}" width="12" height="10" fill="{COBALT}"/>')
    p2.append(f'<text x="{lx + 18}" y="{ly + 7}" class="tick" style="fill:{INK}">2-Aproximacion (&lt;= 2.0)</text>')
    p2.append(f'<rect x="{lx}" y="{ly + 16}" width="12" height="10" fill="{ACCENT}"/>')
    p2.append(f'<text x="{lx + 18}" y="{ly + 25}" class="tick" style="fill:{INK}">Greedy mayor grado</text>')
    p2.append(f'<line x1="{lx}" y1="{ly + 39}" x2="{lx + 14}" y2="{ly + 39}" stroke="{ACCENT}" stroke-width="2.2" stroke-dasharray="4 3"/>')
    p2.append(f'<text x="{lx + 18}" y="{ly + 43}" class="tick" style="fill:{ACCENT};font-weight:700">Cota teorica rho = 2.0</text>')

    sep = f'<line x1="480" y1="16" x2="480" y2="{H - 16}" stroke="{GRID}" stroke-width="1.2"/>'
    return svg_wrap(W, H, "\n".join(p1) + "\n" + sep + "\n" + "\n".join(p2))


def main() -> None:
    if not RES_FILE.exists():
        raise FileNotFoundError(
            f"No existe {RES_FILE}. Ejecuta primero: python3 experimentos.py"
        )
    datos = json.loads(RES_FILE.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    salidas = {
        "razon_vs_n.svg": generar_razon_vs_n(datos),
        "tiempo_vs_n.svg": generar_tiempo_vs_n(datos),
        "escalabilidad_polinomial.svg": generar_escalabilidad(datos),
        "casos_ajustados.svg": generar_casos_ajustados(datos),
    }

    for nombre, contenido in salidas.items():
        ruta = OUT_DIR / nombre
        ruta.write_text(contenido, encoding="utf-8")
        print(f"Generada: {ruta}")


if __name__ == "__main__":
    main()
