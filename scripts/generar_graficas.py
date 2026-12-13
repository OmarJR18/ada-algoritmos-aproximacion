"""
Genera las 2 gráficas experimentales SVG a partir de resultados/resultados.json
(Python puro, sin librerías externas), optimizadas para proyección en pizarra:
  1. graficas/razon_vs_n.svg   -> Razón obtenida (aprox / óptimo) vs n (con cota = 2.0)
  2. graficas/tiempo_vs_n.svg  -> Tiempo de ejecución (ms) vs n: Fuerza bruta vs 2-aprox
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent.parent
RES_FILE = BASE_DIR / "resultados" / "resultados.json"
OUT_DIR = BASE_DIR / "graficas"

COBALT = "#0A369D"
INK = "#0F172A"
MUTED = "#475569"
GRID = "#E2E8F0"
ACCENT = "#FF4D00"
TEAL = "#0D9488"
BG = "#FFFFFF"


def esc(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mapa(val: float, vmin: float, vmax: float, p0: float, p1: float) -> float:
    return p0 + (val - vmin) / (vmax - vmin) * (p1 - p0) if vmax != vmin else (p0 + p1) / 2.0


def svg_wrap(width: int, height: int, body: str) -> str:
    return (
        f'<svg class="exp-chart" xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'preserveAspectRatio="xMidYMid meet" role="img">\n'
        f"<style>"
        f'.exp-chart text{{font-family:"JetBrains Mono",Consolas,Menlo,monospace;fill:{INK}}}'
        f'.exp-chart .title{{font-family:"Space Grotesk","Plus Jakarta Sans",system-ui,sans-serif;font-weight:800;font-size:19px}}'
        f'.exp-chart .sub{{font-family:"Plus Jakarta Sans",system-ui,sans-serif;font-size:13.5px;fill:{MUTED};font-weight:500}}'
        f".exp-chart .tick{{font-size:13px;fill:{MUTED};font-weight:600}}"
        f'.exp-chart .axis-lbl{{font-family:"Plus Jakarta Sans",system-ui,sans-serif;font-size:13.5px;font-weight:700;fill:{INK}}}'
        f".exp-chart .val{{font-size:13.5px;font-weight:700}}"
        f'.exp-chart .leg-txt{{font-family:"Plus Jakarta Sans",system-ui,sans-serif;font-size:13px;font-weight:600;fill:{INK}}}'
        f"</style>\n"
        f'<rect width="{width}" height="{height}" fill="{BG}"/>\n'
        f"{body}\n"
        f"</svg>\n"
    )


def generar_razon_vs_n(datos: Dict[str, Any]) -> str:
    """Gráfica 1: Razón obtenida (aprox / óptimo) vs n para VC y TSP."""
    W, H = 1120, 440
    half = W // 2

    def panel(
        filas: List[Dict[str, Any]],
        ox: float,
        titulo: str,
        subtitulo: str,
        color: str,
        leyenda_arriba: bool,
    ) -> str:
        ml, mr, mt, mb = 74, 28, 72, 62
        x0, x1 = ox + ml, ox + half - mr
        y0, y1 = mt, H - mb
        ymin, ymax = 0.94, 2.16
        ns = [f["n"] for f in filas]
        nmin, nmax = min(ns), max(ns)

        sx = lambda nv: mapa(nv, nmin, nmax, x0 + 16, x1 - 16)
        sy = lambda rv: mapa(rv, ymin, ymax, y1, y0)

        p: List[str] = [
            f'<text x="{ox + 20}" y="30" class="title">{esc(titulo)}</text>',
            f'<text x="{ox + 20}" y="50" class="sub">{esc(subtitulo)}</text>',
        ]

        for yt in [1.0, 1.25, 1.5, 1.75, 2.0]:
            py = sy(yt)
            col_g = "#FCA5A5" if abs(yt - 2.0) < 1e-6 else GRID
            p.append(f'<line x1="{x0:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" stroke="{col_g}" stroke-width="1.2"/>')
            col_t = ACCENT if abs(yt - 2.0) < 1e-6 else MUTED
            fw = "800" if abs(yt - 2.0) < 1e-6 else "600"
            p.append(f'<text x="{x0 - 10:.1f}" y="{py + 4.5:.1f}" text-anchor="end" class="tick" style="fill:{col_t};font-weight:{fw}">{yt:.2f}</text>')

        # Línea de óptimo (1.0) y cota teórica (2.0)
        p.append(f'<line x1="{x0:.1f}" y1="{sy(1.0):.1f}" x2="{x1:.1f}" y2="{sy(1.0):.1f}" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="4 4"/>')
        p.append(f'<line x1="{x0:.1f}" y1="{sy(2.0):.1f}" x2="{x1:.1f}" y2="{sy(2.0):.1f}" stroke="{ACCENT}" stroke-width="3" stroke-dasharray="8 6"/>')
        p.append(f'<text x="{x1 - 4:.1f}" y="{sy(2.0) - 9:.1f}" text-anchor="end" class="val" style="fill:{ACCENT}">COTA MÁXIMA = 2.0</text>')

        # Curva máximo y media
        pts_max = " ".join(f"{sx(f['n']):.1f},{sy(f['razon_max']):.1f}" for f in filas)
        pts_med = " ".join(f"{sx(f['n']):.1f},{sy(f['razon_media']):.1f}" for f in filas)
        p.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="5 4" opacity="0.82" points="{pts_max}"/>')
        p.append(f'<polyline fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round" points="{pts_med}"/>')

        for idx, f in enumerate(filas):
            px = sx(f["n"])
            py_m = sy(f["razon_media"])
            py_x = sy(f["razon_max"])
            p.append(f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y1 + 6:.1f}" stroke="{INK}" stroke-width="1.5"/>')
            p.append(f'<text x="{px:.1f}" y="{y1 + 23:.1f}" text-anchor="middle" class="tick">{f["n"]}</text>')
            p.append(f'<circle cx="{px:.1f}" cy="{py_x:.1f}" r="4.2" fill="{BG}" stroke="{color}" stroke-width="2.2"/>')
            p.append(f'<circle cx="{px:.1f}" cy="{py_m:.1f}" r="5.8" fill="{color}"/>')
            if idx in (0, len(filas) // 2, len(filas) - 1):
                dy = 22 if f["razon_media"] > 1.55 else -12
                p.append(f'<text x="{px:.1f}" y="{py_m + dy:.1f}" text-anchor="middle" class="val" style="fill:{color}">{f["razon_media"]:.2f}</text>')

        # Leyenda en zona libre
        lw, lh = 192, 52
        lx, ly = (x0 + 16, y0 + 46) if leyenda_arriba else (x1 - lw - 10, y1 - lh - 10)
        p.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="6" fill="{BG}" fill-opacity="0.94" stroke="{GRID}" stroke-width="1.2"/>')
        p.append(f'<line x1="{lx + 12}" y1="{ly + 17}" x2="{lx + 38}" y2="{ly + 17}" stroke="{color}" stroke-width="4"/>')
        p.append(f'<circle cx="{lx + 25}" cy="{ly + 17}" r="4.5" fill="{color}"/>')
        p.append(f'<text x="{lx + 46}" y="{ly + 21}" class="leg-txt">Razón promedio</text>')
        p.append(f'<line x1="{lx + 12}" y1="{ly + 37}" x2="{lx + 38}" y2="{ly + 37}" stroke="{color}" stroke-width="2.2" stroke-dasharray="5 4"/>')
        p.append(f'<text x="{lx + 46}" y="{ly + 41}" class="leg-txt">Máximo observado</text>')

        p.append(f'<path d="M{x0:.1f} {y0:.1f} V{y1:.1f} H{x1:.1f}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        p.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 14}" text-anchor="middle" class="axis-lbl">Tamaño de entrada (n)</text>')
        p.append(f'<text x="{ox + 20}" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" class="axis-lbl" transform="rotate(-90 {ox + 20} {(y0 + y1) / 2:.1f})">Razón = Aproximación / Óptimo</text>')
        return "\n".join(p)

    vc_total = sum(f["ensayos"] for f in datos["vc"])
    tsp_total = sum(f["ensayos"] for f in datos["tsp"])
    p1 = panel(datos["vc"], 0, "A. Vertex Cover (n = 4 a 18)", f"{vc_total} grafos aleatorios · nunca supera 2.0", COBALT, False)
    p2 = panel(datos["tsp"], half, "B. TSP Métrico (n = 4 a 10)", f"{tsp_total} mapas euclidianos · nunca supera 2.0", TEAL, True)
    sep = f'<line x1="{half}" y1="18" x2="{half}" y2="{H - 18}" stroke="{GRID}" stroke-width="1.5"/>'
    return svg_wrap(W, H, p1 + "\n" + sep + "\n" + p2)


def generar_tiempo_vs_n(datos: Dict[str, Any]) -> str:
    """Gráfica 2: Tiempo de ejecución (ms, escala lineal clara) Fuerza Bruta vs 2-Aprox."""
    W, H = 1120, 440
    half = W // 2

    def panel(
        filas: List[Dict[str, Any]],
        ox: float,
        titulo: str,
        subtitulo: str,
        ymax: float,
        yticks: List[float],
        etiqueta_fb: str,
        etiqueta_apx: str,
    ) -> str:
        ml, mr, mt, mb = 78, 32, 72, 62
        x0, x1 = ox + ml, ox + half - mr
        y0, y1 = mt, H - mb
        ns = [f["n"] for f in filas]
        nmin, nmax = min(ns), max(ns)

        sx = lambda nv: mapa(nv, nmin, nmax, x0 + 16, x1 - 16)
        sy = lambda tv: mapa(tv, 0.0, ymax, y1, y0)

        p: List[str] = [
            f'<text x="{ox + 20}" y="30" class="title">{esc(titulo)}</text>',
            f'<text x="{ox + 20}" y="50" class="sub">{esc(subtitulo)}</text>',
        ]

        for yt in yticks:
            py = sy(yt)
            p.append(f'<line x1="{x0:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" stroke="{GRID}" stroke-width="1.2"/>')
            p.append(f'<text x="{x0 - 10:.1f}" y="{py + 4.5:.1f}" text-anchor="end" class="tick">{yt:.0f}</text>')

        pts_fb = " ".join(f"{sx(f['n']):.1f},{sy(f['tiempo_fb_ms']):.1f}" for f in filas)
        pts_apx = " ".join(f"{sx(f['n']):.1f},{sy(f['tiempo_apx_ms']):.1f}" for f in filas)
        p.append(f'<polyline fill="none" stroke="{ACCENT}" stroke-width="4" stroke-linejoin="round" points="{pts_fb}"/>')
        p.append(f'<polyline fill="none" stroke="{COBALT}" stroke-width="4" stroke-linejoin="round" points="{pts_apx}"/>')

        for f in filas:
            px = sx(f["n"])
            p.append(f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y1 + 6:.1f}" stroke="{INK}" stroke-width="1.5"/>')
            p.append(f'<text x="{px:.1f}" y="{y1 + 23:.1f}" text-anchor="middle" class="tick">{f["n"]}</text>')
            p.append(f'<circle cx="{px:.1f}" cy="{sy(f["tiempo_fb_ms"]):.1f}" r="5.5" fill="{ACCENT}"/>')
            p.append(f'<rect x="{px - 4.5:.1f}" y="{sy(f["tiempo_apx_ms"]) - 4.5:.1f}" width="9" height="9" rx="1.5" fill="{COBALT}"/>')

        # Etiquetas claras en el último punto
        ult = filas[-1]
        px_u = sx(ult["n"])
        py_fb = sy(ult["tiempo_fb_ms"])
        py_apx = sy(ult["tiempo_apx_ms"])
        p.append(f'<text x="{px_u - 14:.1f}" y="{py_fb + 5:.1f}" text-anchor="end" class="val" style="fill:{ACCENT}">FB: {ult["tiempo_fb_ms"]:.1f} ms</text>')
        p.append(f'<text x="{px_u - 12:.1f}" y="{py_apx - 14:.1f}" text-anchor="end" class="val" style="fill:{COBALT}">2-Aprox: {ult["tiempo_apx_ms"]:.4f} ms</text>')

        # Leyenda arriba izquierda
        lx, ly, lw, lh = x0 + 16, y0 + 14, 250, 54
        p.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="6" fill="{BG}" fill-opacity="0.95" stroke="{GRID}" stroke-width="1.2"/>')
        p.append(f'<line x1="{lx + 12}" y1="{ly + 17}" x2="{lx + 38}" y2="{ly + 17}" stroke="{ACCENT}" stroke-width="4"/>')
        p.append(f'<circle cx="{lx + 25}" cy="{ly + 17}" r="4.5" fill="{ACCENT}"/>')
        p.append(f'<text x="{lx + 46}" y="{ly + 21}" class="leg-txt">{esc(etiqueta_fb)}</text>')
        p.append(f'<line x1="{lx + 12}" y1="{ly + 38}" x2="{lx + 38}" y2="{ly + 38}" stroke="{COBALT}" stroke-width="4"/>')
        p.append(f'<rect x="{lx + 21}" y="{ly + 34}" width="8" height="8" rx="1.5" fill="{COBALT}"/>')
        p.append(f'<text x="{lx + 46}" y="{ly + 42}" class="leg-txt">{esc(etiqueta_apx)}</text>')

        p.append(f'<path d="M{x0:.1f} {y0:.1f} V{y1:.1f} H{x1:.1f}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        p.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 14}" text-anchor="middle" class="axis-lbl">Tamaño de entrada (n)</text>')
        p.append(f'<text x="{ox + 20}" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" class="axis-lbl" transform="rotate(-90 {ox + 20} {(y0 + y1) / 2:.1f})">Tiempo promedio (ms)</text>')
        return "\n".join(p)

    p1 = panel(
        datos["vc"], 0,
        "A. Vertex Cover — Tiempo vs n",
        "Fuerza bruta crece exponencialmente · 2-aprox casi en 0 ms",
        265.0, [0, 50, 100, 150, 200, 250],
        "Fuerza bruta O(2^n · E)",
        "2-Aproximación O(V + E)",
    )
    p2 = panel(
        datos["tsp"], half,
        "B. TSP Métrico — Tiempo vs n",
        "Fuerza bruta se dispara en n = 10 · 2-aprox < 0.04 ms",
        720.0, [0, 150, 300, 450, 600],
        "Fuerza bruta O(n!)",
        "2-Aproximación O(V²)",
    )
    sep = f'<line x1="{half}" y1="18" x2="{half}" y2="{H - 18}" stroke="{GRID}" stroke-width="1.5"/>'
    return svg_wrap(W, H, p1 + "\n" + sep + "\n" + p2)


def main() -> None:
    if not RES_FILE.exists():
        raise FileNotFoundError(f"No existe {RES_FILE}. Ejecuta primero: python3 experimentos.py")
    datos = json.loads(RES_FILE.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for nombre, svg in [
        ("razon_vs_n.svg", generar_razon_vs_n(datos)),
        ("tiempo_vs_n.svg", generar_tiempo_vs_n(datos)),
    ]:
        ruta = OUT_DIR / nombre
        ruta.write_text(svg, encoding="utf-8")
        print(f"Generada: {ruta}")


if __name__ == "__main__":
    main()
