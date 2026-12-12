"""
Construye la presentacion HTML autocontenida (index.html y aproximacion_P_NP.html)
a partir de:
  - resultados/resultados.json (tablas e indicadores 100% reales)
  - graficas/*.svg (graficas vectoriales reales incrustadas inline)

Uso:
    python3 construir_presentacion.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(__file__).resolve().parent
RES_FILE = BASE_DIR / "resultados" / "resultados.json"
GRAF_DIR = BASE_DIR / "graficas"
OUT_INDEX = BASE_DIR / "index.html"
OUT_HTML = BASE_DIR / "aproximacion_P_NP.html"


def cargar_svg_embebido(nombre: str) -> str:
    """Lee un SVG y quita width/height fijos para que escale limpio via viewBox."""
    texto = (GRAF_DIR / nombre).read_text(encoding="utf-8")
    texto = re.sub(r'\s+width="[^"]+"\s+height="[^"]+"', "", texto, count=1)
    return texto.strip()


def tabla_vc_html(datos: Dict[str, Any]) -> str:
    filas = []
    for f in datos["vc_pequeno"]:
        filas.append(
            f"<tr>"
            f"<td><b>{f['n']}</b></td>"
            f"<td>{f['ensayos']}</td>"
            f"<td>{f['opt_media']:.1f}</td>"
            f"<td>{f['apx_media']:.1f}</td>"
            f"<td><b>{f['razon_media']:.3f}</b></td>"
            f"<td>{f['razon_max']:.3f}</td>"
            f"<td>{f['tiempo_fb_ms']:.3f}</td>"
            f"<td>{f['tiempo_apx_ms']:.4f}</td>"
            f"</tr>"
        )
    return "\n".join(filas)


def tabla_tsp_html(datos: Dict[str, Any]) -> str:
    filas = []
    for f in datos["tsp_pequeno"]:
        filas.append(
            f"<tr>"
            f"<td><b>{f['n']}</b></td>"
            f"<td>{f['ensayos']}</td>"
            f"<td>{f['opt_media']:.1f}</td>"
            f"<td>{f['apx_media']:.1f}</td>"
            f"<td><b>{f['razon_media']:.3f}</b></td>"
            f"<td>{f['razon_max']:.3f}</td>"
            f"<td>{f['tiempo_fb_ms']:.3f}</td>"
            f"<td>{f['tiempo_apx_ms']:.4f}</td>"
            f"</tr>"
        )
    return "\n".join(filas)


def tabla_no_metrico_html(datos: Dict[str, Any]) -> str:
    filas = []
    for f in datos["casos_limite"]["tsp_no_metrico"]:
        filas.append(
            f"<tr>"
            f"<td><b>M = {int(f['M']):,}</b></td>"
            f"<td>{f['opt']:.2f}</td>"
            f"<td>{f['apx']:.2f}</td>"
            f"<td class=\"acc\"><b>{f['razon']:.2f}×</b></td>"
            f"</tr>"
        )
    return "\n".join(filas)


def tabla_tsp_tight_html(datos: Dict[str, Any]) -> str:
    seleccion = [f for f in datos["casos_limite"]["tsp_tight"] if f["n"] in (5, 8, 10, 25, 50, 100)]
    filas = []
    for f in seleccion:
        verif = "Fuerza bruta" if f["verificado_fb"] else "Cota exacta"
        filas.append(
            f"<tr>"
            f"<td><b>{f['n']}</b></td>"
            f"<td>{f['opt']:.2f}</td>"
            f"<td>{f['apx']:.1f}</td>"
            f"<td><b>{f['razon']:.4f}</b></td>"
            f"<td>{verif}</td>"
            f"</tr>"
        )
    return "\n".join(filas)


def construir_html(datos: Dict[str, Any]) -> str:
    svg_razon = cargar_svg_embebido("razon_vs_n.svg")
    svg_tiempo = cargar_svg_embebido("tiempo_vs_n.svg")
    svg_escala = cargar_svg_embebido("escalabilidad_polinomial.svg")
    svg_casos = cargar_svg_embebido("casos_ajustados.svg")

    vc_last = datos["vc_pequeno"][-1]
    tsp_last = datos["tsp_pequeno"][-1]
    vc_speedup = vc_last["tiempo_fb_ms"] / vc_last["tiempo_apx_ms"]
    tsp_speedup = tsp_last["tiempo_fb_ms"] / tsp_last["tiempo_apx_ms"]
    total_inst = sum(f["ensayos"] for f in datos["vc_pequeno"]) + sum(
        f["ensayos"] for f in datos["tsp_pequeno"]
    )
    vc_max_all = max(f["razon_max"] for f in datos["vc_pequeno"])
    tsp_max_all = max(f["razon_max"] for f in datos["tsp_pequeno"])
    vc_4000_ms = datos["escalabilidad"]["vc"][-1]["tiempo_ms"]
    tsp_1000_ms = datos["escalabilidad"]["tsp"][-1]["tiempo_ms"]
    tsp_1000_mst = datos["escalabilidad"]["tsp"][-1]["razon_vs_mst"]
    greedy_k50 = datos["casos_limite"]["vc_greedy_contraejemplo"][-1]

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Algoritmos de Aproximación: Vertex Cover y TSP Métrico — ADA</title>
<style>
:root{{
  --cobalt:#0A369D;--dark:#072670;--cream:#F6F4EC;--ink:#111827;--muted:#4B5563;
  --accent:#FF4D00;--teal:#0D9488;--gl:rgba(255,255,255,.11);--gd:rgba(17,24,39,.08);
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;background:#000;overflow:hidden;user-select:none}}
.deck{{width:100vw;height:100vh;position:relative}}
.slide{{
  position:absolute;inset:0;padding:28px 50px 24px;display:flex;flex-direction:column;
  opacity:0;visibility:hidden;pointer-events:none;overflow:hidden;
  transform:translateX(22px);
  transition:opacity .42s cubic-bezier(.16,1,.3,1),transform .42s cubic-bezier(.16,1,.3,1),visibility 0s linear .42s
}}
.slide.active{{opacity:1;visibility:visible;pointer-events:auto;transform:none;transition-delay:0s}}
.slide.active .body>*{{animation:up .5s cubic-bezier(.16,1,.3,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@media(prefers-reduced-motion:reduce){{.slide,.slide.active .body>*{{animation:none!important;transition-duration:.01ms!important}}}}

.blue{{background-color:var(--cobalt);background-image:linear-gradient(to right,var(--gl) 1px,transparent 1px),linear-gradient(to bottom,var(--gl) 1px,transparent 1px);background-size:64px 64px;color:#fff}}
.cream{{background-color:var(--cream);background-image:linear-gradient(to right,var(--gd) 1px,transparent 1px),linear-gradient(to bottom,var(--gd) 1px,transparent 1px);background-size:64px 64px;color:var(--ink)}}

.top{{display:flex;justify-content:space-between;align-items:center;font-family:Consolas,Menlo,monospace;font-size:12px;letter-spacing:.08em;text-transform:uppercase;border-bottom:1px solid currentColor;padding-bottom:8px;opacity:.88;flex-shrink:0}}
.bot{{border-bottom:0;border-top:1px solid currentColor;padding:8px 0 0;margin-top:8px}}
.body{{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0;gap:12px;padding:10px 0}}

h1,h2{{font-family:'Arial Black',Impact,sans-serif;font-weight:900;text-transform:uppercase;letter-spacing:-.03em;line-height:.96}}
h2{{font-size:clamp(26px,3.8vw,52px);margin-bottom:4px}}
.acc{{color:var(--accent)}}.blue .acc{{color:#FF7833}}
.lead{{font-size:clamp(14px,1.45vw,20px);line-height:1.48;max-width:980px;opacity:.93}}
.small{{font-size:clamp(12px,1.1vw,15px);line-height:1.45;opacity:.88}}

.g2{{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:stretch}}
.g2c{{display:grid;grid-template-columns:1fr 1fr;gap:26px;align-items:center}}
.g2w{{display:grid;grid-template-columns:1.15fr .85fr;gap:24px;align-items:center}}
.g3{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-items:stretch}}
.g4{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;align-items:stretch}}

.card{{border:1.5px solid currentColor;padding:18px 20px;display:flex;flex-direction:column;justify-content:flex-start;transition:transform .35s cubic-bezier(.16,1,.3,1),box-shadow .35s ease}}
.blue .card{{background:rgba(7,38,112,.62)}}
.cream .card{{background:rgba(255,255,255,.82)}}
.card.darkcard{{background:#111827!important;color:#F6F4EC!important;border-color:#111827}}
.card.darkcard .tag{{color:#FF7833}}
.slide.active .card:hover{{transform:translateY(-3px);box-shadow:10px 12px 0 rgba(17,24,39,.12)}}
.card h3{{font-size:clamp(15px,1.45vw,20px);font-weight:800;text-transform:uppercase;letter-spacing:-.02em;margin-bottom:8px}}
.card p,.card li{{font-size:clamp(12.5px,1.15vw,16px);line-height:1.48}}
.card ul,.card ol{{padding-left:18px}}
.card li+li{{margin-top:5px}}

.tag{{font-family:Consolas,Menlo,monospace;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;margin-bottom:7px;opacity:.82}}
.pill{{display:inline-block;border:1px solid currentColor;padding:2px 9px;font-family:Consolas,Menlo,monospace;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}}
.pill.hot{{background:var(--accent);border-color:var(--accent);color:#fff}}
.badge{{border:1px solid currentColor;padding:2px 10px;font-weight:700}}

.formula{{font-family:Consolas,Menlo,monospace;font-size:clamp(17px,2.2vw,30px);font-weight:700;padding:14px 20px;border:2px solid currentColor;text-align:center;margin:6px 0}}
.blue .formula{{background:rgba(6,28,84,.5)}}
.cream .formula{{background:#fff}}

pre{{font-family:Consolas,Menlo,monospace;font-size:clamp(11.5px,1.08vw,15px);line-height:1.5;white-space:pre-wrap;overflow-x:auto}}
.codebox{{background:#0B132B;color:#E5E7EB;border:1.5px solid rgba(255,255,255,.3);padding:14px 16px}}
.codebox .kw{{color:#FF7833;font-weight:700}}.codebox .cm{{color:#93B0E8}}.codebox .fn{{color:#5EEAD4;font-weight:700}}

.stage{{border:1.5px solid currentColor;padding:14px 16px;display:flex;flex-direction:column;align-items:center;position:relative}}
.blue .stage{{background:rgba(6,28,84,.72)}}
.cream .stage{{background:#fff}}
.stage svg{{width:100%;height:auto;max-height:54vh;display:block}}
.chartstage{{border:1.5px solid var(--ink);background:#fff;padding:10px 14px;display:flex;flex-direction:column;align-items:center}}
.chartstage svg{{width:100%;height:auto;max-height:58vh;display:block}}

.lbl{{font-family:Consolas,Menlo,monospace;font-size:12px;text-transform:uppercase;letter-spacing:.06em;opacity:.88;margin-bottom:8px;text-align:center;font-weight:700}}
.ctrls{{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;justify-content:center}}
.btn{{background:transparent;color:inherit;border:1.5px solid currentColor;padding:6px 12px;font-family:Consolas,Menlo,monospace;font-size:11.5px;font-weight:700;text-transform:uppercase;cursor:pointer;transition:background .2s,color .2s}}
.btn:hover,.btn.on{{background:var(--accent);border-color:var(--accent);color:#fff}}

table{{width:100%;border-collapse:collapse;font-family:Consolas,Menlo,monospace;font-size:clamp(10.5px,1vw,13.5px)}}
th,td{{border:1px solid currentColor;padding:5px 6px;text-align:center}}
.cream th{{background:rgba(10,54,157,.1);font-weight:800}}
.blue th{{background:rgba(255,255,255,.12);font-weight:800}}
.cream tr:nth-child(even) td{{background:rgba(17,24,39,.03)}}

.kpi-strip{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.kbox{{border:1.5px solid currentColor;padding:10px 14px;background:rgba(255,255,255,.78)}}
.blue .kbox{{background:rgba(7,38,112,.6)}}
.kbox .knum{{font-family:'Arial Black',Impact,sans-serif;font-size:clamp(20px,2.2vw,30px);line-height:1.05;color:var(--accent)}}
.blue .kbox .knum{{color:#FF7833}}
.kbox .ktxt{{font-family:Consolas,Menlo,monospace;font-size:11px;text-transform:uppercase;margin-top:3px;opacity:.85}}

/* Hero slide */
.hero{{position:relative;flex:1;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.giant{{font-family:'Arial Black',Impact,sans-serif;font-weight:900;font-size:clamp(54px,10.5vw,156px);line-height:.88;letter-spacing:-.04em;text-transform:uppercase;white-space:nowrap;z-index:2}}
.sculpt{{position:absolute;width:44vh;height:44vh;max-width:410px;max-height:410px;z-index:5;pointer-events:none;filter:drop-shadow(0 28px 36px rgba(0,0,0,.45));transform-origin:50% 52%}}
.slide.active .sculpt{{animation:float 6s .35s ease-in-out infinite}}
@keyframes float{{0%,100%{{transform:translateY(0) rotateZ(-1.5deg)}}50%{{transform:translateY(-8px) rotateZ(1.5deg)}}}}
.caption{{position:absolute;bottom:14px;left:0;max-width:480px;font-size:14px;line-height:1.5;z-index:10;background:rgba(7,38,112,.86);backdrop-filter:blur(6px);padding:14px 18px;border-left:3px solid var(--accent)}}
.kpi{{position:absolute;bottom:14px;right:0;text-align:right;z-index:10;display:flex;gap:24px}}
.kpi .num{{font-family:'Arial Black',Impact,sans-serif;font-size:clamp(34px,4vw,52px);line-height:1}}
.kl{{font-family:Consolas,Menlo,monospace;font-size:11px;letter-spacing:.08em;text-transform:uppercase;opacity:.85;margin-top:4px}}

/* Navigation bar & overlays */
.bar{{position:fixed;left:0;bottom:0;height:4px;background:var(--accent);transition:width .3s;z-index:60}}
.navhint{{cursor:pointer;text-decoration:underline dotted;text-underline-offset:3px}}
.notes-drawer{{
  position:fixed;left:50%;bottom:14px;transform:translateX(-50%);width:min(920px,92vw);
  background:rgba(17,24,39,.95);color:#F6F4EC;border:2px solid var(--accent);
  padding:14px 18px;z-index:80;display:none;font-size:13.5px;line-height:1.5;
  box-shadow:0 18px 40px rgba(0,0,0,.45)
}}
.notes-drawer.open{{display:block}}
.notes-head{{display:flex;justify-content:space-between;font-family:Consolas,Menlo,monospace;font-size:11px;text-transform:uppercase;color:#FF7833;margin-bottom:6px;letter-spacing:.08em}}

.overview{{
  position:fixed;inset:0;background:rgba(7,15,36,.94);z-index:90;display:none;
  padding:28px 40px;overflow-y:auto;color:#fff
}}
.overview.open{{display:block}}
.ov-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin-top:16px}}
.ov-item{{border:1.5px solid rgba(255,255,255,.28);padding:12px 14px;cursor:pointer;background:rgba(10,54,157,.35);transition:border-color .2s,background .2s}}
.ov-item:hover,.ov-item.cur{{border-color:var(--accent);background:rgba(255,77,0,.22)}}
.ov-item .ov-n{{font-family:Consolas,Menlo,monospace;font-size:11px;color:#FF7833;font-weight:700}}
.ov-item .ov-t{{font-size:14px;font-weight:700;margin-top:4px}}
.ov-item .ov-b{{font-size:11px;opacity:.75;margin-top:4px;font-family:Consolas,Menlo,monospace}}
</style>
</head>
<body>
<div class="deck" id="deck">

<!-- ==================== BLOQUE 1: FUNDAMENTOS P y NP ==================== -->

<section class="slide blue active" data-block="Bloque 1 · Fundamentos" data-title="Portada" data-time="0:00–0:30" data-note="Presentar el tema, el objetivo central (cuando el óptimo es intratable, diseñamos algoritmos polinomiales con garantía formal <= 2x) y anticipar que todo fue implementado y medido en Python sobre 371 instancias reales.">
<div class="top"><span>Análisis y Diseño de Algoritmos · Clases P y NP</span><span class="badge">Exposición Final · 12 min</span></div>
<div class="hero">
<div class="giant">Aproximación</div>
<svg class="sculpt" viewBox="0 0 400 400" fill="none">
<defs>
<radialGradient id="sw" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FFFFFF"/><stop offset="55%" stop-color="#D8E2F3"/><stop offset="100%" stop-color="#6B84B8"/></radialGradient>
<radialGradient id="sa" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FF9E6D"/><stop offset="55%" stop-color="#FF4D00"/><stop offset="100%" stop-color="#8A2500"/></radialGradient>
<linearGradient id="rg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#FFFFFF"/><stop offset="100%" stop-color="#93B0E8"/></linearGradient>
</defs>
<line x1="200" y1="45" x2="85" y2="145" stroke="url(#rg)" stroke-width="5"/>
<line x1="200" y1="45" x2="315" y2="135" stroke="url(#rg)" stroke-width="5"/>
<line x1="200" y1="45" x2="205" y2="205" stroke="#FF6A2B" stroke-width="6"/>
<line x1="85" y1="145" x2="205" y2="205" stroke="url(#rg)" stroke-width="5"/>
<line x1="315" y1="135" x2="205" y2="205" stroke="url(#rg)" stroke-width="5"/>
<line x1="85" y1="145" x2="115" y2="295" stroke="#FF6A2B" stroke-width="6"/>
<line x1="315" y1="135" x2="290" y2="290" stroke="url(#rg)" stroke-width="5"/>
<line x1="205" y1="205" x2="115" y2="295" stroke="url(#rg)" stroke-width="5"/>
<line x1="205" y1="205" x2="290" y2="290" stroke="#FF6A2B" stroke-width="6"/>
<line x1="115" y1="295" x2="290" y2="290" stroke="url(#rg)" stroke-width="5"/>
<line x1="200" y1="355" x2="115" y2="295" stroke="url(#rg)" stroke-width="5"/>
<line x1="200" y1="355" x2="290" y2="290" stroke="url(#rg)" stroke-width="5"/>
<circle cx="200" cy="45" r="22" fill="url(#sw)"/><circle cx="85" cy="145" r="24" fill="url(#sa)"/><circle cx="315" cy="135" r="20" fill="url(#sw)"/><circle cx="205" cy="205" r="28" fill="url(#sa)"/><circle cx="115" cy="295" r="22" fill="url(#sw)"/><circle cx="290" cy="290" r="25" fill="url(#sa)"/><circle cx="200" cy="355" r="19" fill="url(#sw)"/>
</svg>
<div class="caption"><strong>VERTEX COVER &amp; TSP MÉTRICO</strong><br>Algoritmos polinomiales con garantía matemática <span class="acc">ρ ≤ 2</span>, demostraciones formales y verificación experimental propia en Python.</div>
<div class="kpi">
  <div><div class="num">{total_inst}</div><div class="kl">Instancias exactas</div></div>
  <div><div class="num">≤ 2.0×</div><div class="kl">Cota demostrada</div></div>
</div>
</div>
<div class="top bot"><span>Teclas: ←/→ avanzar · G índice · N notas · F pantalla completa</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 1 · Fundamentos" data-title="Clases P, NP, NP-completo y NP-difícil" data-time="0:30–1:20" data-note="Aclarar la distinción entre decisión (NP-completo) y optimización (NP-difícil). Subrayar que el MST está en P, por eso lo usaremos como bloque constructor para aproximar TSP.">
<div class="top"><span>Bloque 1 · Fundamentos de complejidad</span><span class="pill">Asumiendo P ≠ NP</span></div>
<div class="body">
<h2>Mapa de complejidad: <span class="acc">P vs NP</span></h2>
<div class="g2w">
<div class="stage">
<div class="lbl">Jerarquía de clases (bajo P ≠ NP)</div>
<svg viewBox="0 0 500 285">
  <!-- NP-dificil -->
  <ellipse cx="295" cy="118" rx="185" ry="102" fill="rgba(255,77,0,.10)" stroke="#FF4D00" stroke-width="2.2" stroke-dasharray="6 4"/>
  <text x="395" y="45" font-family="Consolas,monospace" font-size="13" font-weight="bold" fill="#FF4D00" text-anchor="middle">NP-DIFÍCIL</text>
  <text x="395" y="61" font-family="Consolas,monospace" font-size="10.5" fill="#111827" text-anchor="middle">Optimización: mín VC, mín TSP</text>
  <!-- NP -->
  <ellipse cx="200" cy="160" rx="175" ry="112" fill="rgba(10,54,157,.09)" stroke="#0A369D" stroke-width="2.4"/>
  <text x="95" y="84" font-family="Consolas,monospace" font-size="14" font-weight="bold" fill="#0A369D">NP</text>
  <text x="95" y="100" font-family="Consolas,monospace" font-size="10.5" fill="#111827">Verificable en</text>
  <text x="95" y="113" font-family="Consolas,monospace" font-size="10.5" fill="#111827">tiempo polinomial</text>
  <!-- NP-completo (interseccion) -->
  <ellipse cx="240" cy="128" rx="92" ry="44" fill="rgba(255,77,0,.22)" stroke="#FF4D00" stroke-width="2.4"/>
  <text x="240" y="123" font-family="Consolas,monospace" font-size="12.5" font-weight="bold" fill="#111827" text-anchor="middle">NP-COMPLETO</text>
  <text x="240" y="140" font-family="Consolas,monospace" font-size="10.5" fill="#111827" text-anchor="middle">VC (decisión), TSP (decisión)</text>
  <!-- P -->
  <ellipse cx="168" cy="215" rx="108" ry="44" fill="#0A369D"/>
  <text x="168" y="209" font-family="Consolas,monospace" font-size="14" font-weight="bold" fill="#fff" text-anchor="middle">P · O(nᵏ)</text>
  <text x="168" y="226" font-family="Consolas,monospace" font-size="10.5" fill="#DCE6FA" text-anchor="middle">MST (Prim), BFS/DFS, Ordenar</text>
</svg>
</div>
<div style="display:flex;flex-direction:column;gap:12px">
  <div class="card"><div class="tag">CLASE P</div><p>Problemas de decisión resolubles por un algoritmo determinista en tiempo polinomial <b>O(nᵏ)</b>. Ejemplo clave para hoy: <b>MST (Prim)</b> en O(V²).</p></div>
  <div class="card"><div class="tag">CLASE NP</div><p>Problemas cuya solución candidata (certificado) se <b>verifica</b> en tiempo polinomial. En VC basta revisar las E aristas en O(E).</p></div>
  <div class="card darkcard"><div class="tag">DECISIÓN vs OPTIMIZACIÓN</div><p><b>NP-completo</b> aplica a decisión («¿existe cobertura ≤ k?»). Sus versiones de <b>optimización</b> («hallar el mínimo») son <b>NP-difíciles</b>.</p></div>
</div>
</div>
</div>
<div class="top bot"><span>Bloque 1 · Fundamentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Bloque 1 · Fundamentos" data-title="El dilema de la intratabilidad" data-time="1:20–2:00" data-note="Recalcar que una heurística común NO tiene garantía matemática de peor caso, mientras que un algoritmo de aproximación sí entrega una cota demostrada para TODA instancia.">
<div class="top"><span>Bloque 1 · Fundamentos de complejidad</span><span class="pill hot">¿Cómo enfrentamos lo NP-difícil?</span></div>
<div class="body">
<h2>Exacto vs. Heurística vs. <span class="acc">Aproximación</span></h2>
<div class="g3">
  <div class="card">
    <div class="tag">1. ALGORITMO EXACTO</div>
    <h3>Fuerza Bruta</h3>
    <p>Garantiza el óptimo global <b>C*</b>, pero explora espacios exponenciales o factoriales:</p>
    <ul style="margin-top:8px">
      <li>Vertex Cover: <b>2ⁿ</b> subconjuntos</li>
      <li>TSP: <b>(n−1)!/2</b> ciclos únicos</li>
      <li>Con n = 25 en TSP ya supera 10²³ recorridos.</li>
    </ul>
  </div>
  <div class="card">
    <div class="tag">2. HEURÍSTICA SIN COTA</div>
    <h3>Rápida, pero frágil</h3>
    <p>Aplica una regla intuitiva que suele dar buenos resultados en casos típicos, pero <b>no ofrece garantía</b> en el peor caso.</p>
    <ul style="margin-top:8px">
      <li>Ej.: greedy de mayor grado en VC.</li>
      <li>Veremos instancias reales donde rompe la cota 2 (llega a <b>3.14×</b>).</li>
    </ul>
  </div>
  <div class="card" style="border-color:#FF7833;border-width:2.5px">
    <div class="tag" style="color:#FF7833">3. NUESTRO ENFOQUE</div>
    <h3>Algoritmo ρ-Aproximado</h3>
    <p>Combina <b>tiempo polinomial</b> con una <b>demostración formal</b> válida para <b>toda</b> instancia de entrada:</p>
    <ul style="margin-top:8px">
      <li>Nunca supera ρ veces el óptimo.</li>
      <li>Relajamos exactitud para ganar tratabilidad con riesgo acotado.</li>
    </ul>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 1 · Fundamentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 1 · Fundamentos" data-title="Factor de aproximación y objetivos" data-time="2:00–2:30" data-note="Definir formalmente el factor de aproximación rho y explicar el truco central de las demostraciones: como no conocemos C*, acotamos C contra una cota inferior computable (matching A en VC, MST T en TSP).">
<div class="top"><span>Bloque 1 · Fundamentos de complejidad</span><span class="pill">Definición formal</span></div>
<div class="body">
<h2>Factor de <span class="acc">aproximación ρ</span></h2>
<p class="lead">Para un problema de minimización con costo positivo, un algoritmo polinomial es <b>ρ-aproximado</b> si en <b>toda</b> instancia produce una solución factible de costo <b>C</b> tal que:</p>
<div class="formula">1 ≤ C / C* ≤ ρ &nbsp;&nbsp; (en este trabajo: ρ = 2)</div>
<div class="g2">
  <div class="card">
    <div class="tag">LA GRAN PREGUNTA DE LA DEMOSTRACIÓN</div>
    <h3>¿Cómo acotar sin conocer C*?</h3>
    <p>No podemos calcular C* en tiempo polinomial. El truco teórico en ambos problemas es hallar una <b>cota inferior computable L ≤ C*</b> y demostrar que nuestra solución cumple <b>C ≤ 2·L ≤ 2·C*</b>.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">NUESTRAS DOS COTAS INFERIORES</div>
    <ul>
      <li><b>Vertex Cover:</b> un <i>matching</i> maximal <b>A</b> cumple |A| ≤ |C*| y |C| = 2|A|.</li>
      <li><b>TSP Métrico:</b> el MST <b>T</b> cumple c(T) ≤ c(H*) y c(H) ≤ 2·c(T).</li>
    </ul>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 1 · Fundamentos</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== BLOQUE 2: VERTEX COVER ==================== -->

<section class="slide blue" data-block="Bloque 2 · Vertex Cover" data-title="Definición de Vertex Cover" data-time="2:30–3:10" data-note="Presentar Vertex Cover con una analogía concreta (instalar sensores en routers para vigilar todos los enlaces). Aclarar que pertenece a NP porque validar una cobertura cuesta O(E).">
<div class="top"><span>Bloque 2 · Vertex Cover</span><span class="pill">NP-completo / NP-difícil</span></div>
<div class="body">
<h2>Problema <span class="acc">Vertex Cover</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">DEFINICIÓN FORMAL</div>
    <h3>Cobertura mínima de vértices</h3>
    <p>Dado un grafo no dirigido <b>G = (V, E)</b>, encontrar un subconjunto <b>C ⊆ V</b> de cardinalidad mínima tal que toda arista <b>(u, v) ∈ E</b> tenga al menos un extremo en C:</p>
    <div class="formula" style="font-size:18px;padding:10px">∀ (u, v) ∈ E : u ∈ C ∨ v ∈ C</div>
    <p class="small">Minimizar |C|.</p>
  </div>
  <div class="card">
    <div class="tag">CONTEXTO Y COMPLEJIDAD</div>
    <ul>
      <li><b>Aplicación práctica:</b> colocar el menor número de monitores en routers para inspeccionar todos los enlaces de una red, o cámaras en cruces de pasillos.</li>
      <li><b>Verificación (NP):</b> comprobar si C cubre todas las aristas toma solo <b>O(E)</b>.</li>
      <li><b>Fuerza bruta:</b> probar los 2ⁿ subconjuntos cuesta <b>O(2ⁿ · E)</b>.</li>
      <li><b>2-Aproximación:</b> corre en tiempo lineal <b>O(V + E)</b>.</li>
    </ul>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 2 · Vertex Cover</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Bloque 2 · Vertex Cover" data-title="Algoritmo 2-aproximado de Vertex Cover" data-time="3:10–3:50" data-note="Explicar que al recorrer cada arista (u,v) con el arreglo booleano en_cobertura[], si ni u ni v están marcados significa exactamente que (u,v) sigue en E'. Eso implementa la eliminación de incidentes en O(V+E).">
<div class="top"><span>Bloque 2 · Vertex Cover</span><span class="pill">Gavril / Yannakakis · O(V + E)</span></div>
<div class="body">
<h2>Algoritmo <span class="acc">2-aproximado</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">PSEUDOCÓDIGO</div>
<pre>1. C ← ∅,  A ← ∅,  E' ← E
2. Mientras E' ≠ ∅:
     a) tomar una arista arbitraria (u, v) ∈ E'
     b) A ← A ∪ &#123;(u, v)&#125;
     c) C ← C ∪ &#123;u, v&#125;
     d) eliminar de E' toda arista
        incidente a u o a v
3. retornar C</pre>
    <p class="small" style="margin-top:10px"><b>Clave de implementación:</b> no hace falta borrar físicamente aristas de listas; un arreglo <code>en_cobertura[v]</code> logra el mismo efecto en una sola pasada.</p>
  </div>
  <div class="codebox">
    <div class="tag" style="color:#5EEAD4">IMPLEMENTACIÓN REAL · vertex_cover.py</div>
<pre><span class="kw">def</span> <span class="fn">vertex_cover_2approx</span>(n, aristas):
    en_cobertura = [<span class="kw">False</span>] * n
    cobertura = set()
    matching = []

    <span class="kw">for</span> u, v <span class="kw">in</span> aristas:
        <span class="cm"># Equivale a: (u, v) sigue en E'</span>
        <span class="kw">if not</span> en_cobertura[u] <span class="kw">and not</span> en_cobertura[v]:
            en_cobertura[u] = en_cobertura[v] = <span class="kw">True</span>
            cobertura.add(u)
            cobertura.add(v)
            matching.append((u, v))

    <span class="kw">return</span> cobertura, matching</pre>
    <p class="small" style="margin-top:10px;color:#DCE6FA"><b>Complejidad:</b> inicialización O(V) + un bucle sobre E → <b>O(V + E)</b>.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 2 · Vertex Cover</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Bloque 2 · Vertex Cover" data-title="Simulación paso a paso: Vertex Cover" data-time="3:50–4:30" data-note="Hacer clic paso a paso en los botones: (B,C) borra 5 aristas incidentes, luego (E,F) cubre la restante -> |C|=4. Finalmente presionar 'Óptimo C*' para mostrar {{B,C,E}} de tamaño 3 y razón 4/3 = 1.333.">
<div class="top"><span>Bloque 2 · Vertex Cover</span><span class="pill hot">Demo interactiva</span></div>
<div class="body">
<div class="g2c">
<div>
  <h2>Paso a <span class="acc">paso</span></h2>
  <p class="lead">Grafo con 6 vértices y 7 aristas (el mismo que ejecuta <code>demo.py</code>).</p>
  <div class="card" style="margin-top:14px">
    <div class="tag">TRAZA DE EJECUCIÓN</div>
    <ul id="vc-trace">
      <li>Elegimos <b>(B, C)</b> → C = &#123;B, C&#125;; se eliminan 5 aristas incidentes.</li>
      <li>Queda únicamente <b>(E, F)</b> → C = &#123;B, C, E, F&#125;.</li>
      <li>Matching <b>A = &#123;(B,C), (E,F)&#125;</b> (|A| = 2).</li>
      <li>Óptimo exacto: <b>C* = &#123;B, C, E&#125;</b> (|C*| = 3) → razón <b>4/3 = 1.333 ≤ 2</b>.</li>
    </ul>
  </div>
</div>
<div class="stage">
<div class="lbl" id="vcs">Grafo original: 6 vértices, 7 aristas</div>
<svg viewBox="0 0 430 270">
<g stroke="rgba(255,255,255,.42)" stroke-width="3">
<line id="e-ab" x1="80" y1="60" x2="210" y2="45"/><line id="e-ac" x1="80" y1="60" x2="90" y2="205"/><line id="e-bc" x1="210" y1="45" x2="90" y2="205"/><line id="e-bd" x1="210" y1="45" x2="235" y2="210"/><line id="e-be" x1="210" y1="45" x2="350" y2="85"/><line id="e-cd" x1="90" y1="205" x2="235" y2="210"/><line id="e-ef" x1="350" y1="85" x2="345" y2="215"/>
</g>
<g font-family="Consolas,monospace" font-weight="bold" fill="#fff" text-anchor="middle" stroke-width="2.5">
<g id="n-a"><circle cx="80" cy="60" r="20" fill="#072670" stroke="#fff"/><text x="80" y="65">A</text></g>
<g id="n-b"><circle cx="210" cy="45" r="20" fill="#072670" stroke="#fff"/><text x="210" y="50">B</text></g>
<g id="n-c"><circle cx="90" cy="205" r="20" fill="#072670" stroke="#fff"/><text x="90" y="210">C</text></g>
<g id="n-d"><circle cx="235" cy="210" r="20" fill="#072670" stroke="#fff"/><text x="235" y="215">D</text></g>
<g id="n-e"><circle cx="350" cy="85" r="20" fill="#072670" stroke="#fff"/><text x="350" y="90">E</text></g>
<g id="n-f"><circle cx="345" cy="215" r="20" fill="#072670" stroke="#fff"/><text x="345" y="220">F</text></g>
</g>
</svg>
<div class="ctrls">
<button class="btn on" data-vc="0">Inicio</button>
<button class="btn" data-vc="1">1. (B,C)</button>
<button class="btn" data-vc="2">2. (E,F)</button>
<button class="btn" data-vc="3">2-Aprox (4)</button>
<button class="btn" data-vc="4">Óptimo C* (3)</button>
</div>
</div>
</div>
</div>
<div class="top bot"><span>Bloque 2 · Vertex Cover</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 2 · Vertex Cover" data-title="Demostración formal: |C| ≤ 2|C*|" data-time="4:30–5:10" data-note="Esta es una de las demostraciones obligatorias del enunciado. Recalcar los 4 pasos lógicos: factibilidad, aristas disjuntas (matching), cota inferior |C*| >= |A|, y cierre |C| = 2|A| <= 2|C*|.">
<div class="top"><span>Bloque 2 · Vertex Cover</span><span class="pill">Teorema de aproximación</span></div>
<div class="body">
<h2>Demostración: <span class="acc">|C| ≤ 2 · |C*|</span></h2>
<div class="formula">|C| = 2 · |A| ≤ 2 · |C*| &nbsp;⟹&nbsp; |C| / |C*| ≤ 2</div>
<div class="g4">
  <div class="card">
    <div class="tag">PASO 1 · VALIDEZ</div>
    <h3>C es cobertura</h3>
    <p>El bucle solo termina cuando <b>E' = ∅</b>. Toda arista borrada era incidente a algún vértice agregado a C, así que toda arista de E queda cubierta.</p>
  </div>
  <div class="card">
    <div class="tag">PASO 2 · MATCHING</div>
    <h3>A son disjuntas</h3>
    <p>Sea <b>A</b> el conjunto de aristas elegidas. Al eliminar las incidentes a u y v en cada iteración, ninguna pareja de aristas en A comparte vértices.</p>
  </div>
  <div class="card">
    <div class="tag">PASO 3 · COTA INFERIOR</div>
    <h3>|C*| ≥ |A|</h3>
    <p>Cualquier cobertura óptima <b>C*</b> debe cubrir cada arista de A. Como son disjuntas, ningún vértice cubre dos aristas de A; luego C* necesita al menos 1 vértice por arista de A.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">PASO 4 · CONCLUSIÓN</div>
    <h3>Factor 2</h3>
    <p>El algoritmo agrega exactamente 2 vértices distintos por cada arista de A:</p>
    <p style="margin-top:8px;font-family:Consolas,monospace;color:#FF7833"><b>|C| = 2|A| ≤ 2|C*|</b></p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 2 · Vertex Cover</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 2 · Vertex Cover" data-title="Cota ajustada y por qué falla Greedy por grado" data-time="5:10–5:45" data-note="Anticiparse a la pregunta clásica del profesor: '¿Por qué no elegir el vértice de mayor grado?' Mostrar que la cota 2 es ajustada (matching/estrella) y que greedy de mayor grado rompe 2 y crece como O(log n).">
<div class="top"><span>Bloque 2 · Vertex Cover</span><span class="pill">Análisis fino</span></div>
<div class="body">
<h2>Cota ajustada y <span class="acc">trampa del Greedy</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">LA COTA 2 ES AJUSTADA (TIGHT)</div>
    <h3>Alcanza ρ = 2.000 exacto</h3>
    <p>Existen familias de grafos donde la 2-aproximación entrega exactamente el doble del óptimo:</p>
    <svg viewBox="0 0 420 128" style="width:100%;margin:10px 0">
      <!-- Matching 3*K2 -->
      <text x="95" y="18" font-family="Consolas,monospace" font-size="11.5" font-weight="bold" fill="#0A369D" text-anchor="middle">Matching k·K₂ (k=3)</text>
      <g stroke="#111827" stroke-width="2.5">
        <line x1="35" y1="42" x2="155" y2="42"/><line x1="35" y1="74" x2="155" y2="74"/><line x1="35" y1="106" x2="155" y2="106"/>
      </g>
      <g fill="#FF4D00"><circle cx="35" cy="42" r="9"/><circle cx="155" cy="42" r="9"/><circle cx="35" cy="74" r="9"/><circle cx="155" cy="74" r="9"/><circle cx="35" cy="106" r="9"/><circle cx="155" cy="106" r="9"/></g>
      <text x="95" y="124" font-family="Consolas,monospace" font-size="10.5" fill="#111827" text-anchor="middle">|C*|=k, |C|=2k → ρ = 2.00</text>
      <!-- Estrella K1,4 -->
      <line x1="210" y1="10" x2="210" y2="122" stroke="#D1D5DB" stroke-width="1.5"/>
      <text x="315" y="18" font-family="Consolas,monospace" font-size="11.5" font-weight="bold" fill="#0A369D" text-anchor="middle">Estrella K₁,ₘ</text>
      <g stroke="#111827" stroke-width="2.5">
        <line x1="315" y1="72" x2="255" y2="42"/><line x1="315" y1="72" x2="375" y2="42"/>
        <line x1="315" y1="72" x2="255" y2="102"/><line x1="315" y1="72" x2="375" y2="102"/>
      </g>
      <circle cx="315" cy="72" r="10" fill="#FF4D00"/><circle cx="255" cy="42" r="9" fill="#FF4D00"/>
      <circle cx="375" cy="42" r="8" fill="#E5E7EB" stroke="#111827" stroke-width="2"/><circle cx="255" cy="102" r="8" fill="#E5E7EB" stroke="#111827" stroke-width="2"/><circle cx="375" cy="102" r="8" fill="#E5E7EB" stroke="#111827" stroke-width="2"/>
      <text x="315" y="124" font-family="Consolas,monospace" font-size="10.5" fill="#111827" text-anchor="middle">|C*|=1, |C|=2 → ρ = 2.00</text>
    </svg>
    <p class="small">Por tanto, el factor 2 no es flojedad del análisis: es el peor caso real del algoritmo.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">¿POR QUÉ NO ELEGIR EL VÉRTICE DE MAYOR GRADO?</div>
    <h3>Greedy por grado NO es 2-aprox</h3>
    <p>Aunque parece más «inteligente», el algoritmo voraz que toma siempre el nodo de mayor grado tiene razón de peor caso <b>Ω(log n)</b> (sin cota constante).</p>
    <p style="margin-top:10px">En nuestro contraejemplo bipartito real (<code>k = {greedy_k50['k']}</code>, <code>n = {greedy_k50['n']}</code>, óptimo ≤ {greedy_k50['opt_max']}):</p>
    <ul style="margin-top:8px">
      <li><b>Greedy por grado:</b> {greedy_k50['greedy_tam']} vértices → <span style="color:#FF7833"><b>≥ {greedy_k50['greedy_razon_min']:.2f}× (¡rompe cota 2!)</b></span></li>
      <li><b>Nuestra 2-aprox:</b> {greedy_k50['apx2_tam']} vértices → <span style="color:#5EEAD4"><b>≤ {greedy_k50['apx2_razon_min']:.2f}× (garantizado ≤ 2)</b></span></li>
    </ul>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 2 · Vertex Cover</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== BLOQUE 3: TSP MÉTRICO ==================== -->

<section class="slide blue" data-block="Bloque 3 · TSP Métrico" data-title="Definición de TSP Métrico" data-time="5:45–6:25" data-note="Definir TSP y remarcar que la condición métrica (desigualdad triangular) es natural en mapas y distancias euclidianas, y además es teóricamente indispensable para tener factor constante.">
<div class="top"><span>Bloque 3 · TSP Métrico</span><span class="pill">Problema del Viajante</span></div>
<div class="body">
<h2>TSP <span class="acc">Métrico</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">DEFINICIÓN FORMAL</div>
    <h3>Ciclo hamiltoniano mínimo</h3>
    <p>Dado un grafo completo no dirigido <b>G = (V, E)</b> con función de costos no negativos <b>c(u, v)</b>, hallar un ciclo simple <b>H</b> que visite exactamente una vez cada vértice y minimice:</p>
    <div class="formula" style="font-size:18px;padding:10px">c(H) = ∑ c(vᵢ, vᵢ₊₁) + c(vₙ₋₁, v₀)</div>
    <p class="small">Aplicaciones: logística de reparto, perforación de circuitos PCB, secuenciación.</p>
  </div>
  <div class="card" style="border-color:#FF7833;border-width:2.5px">
    <div class="tag" style="color:#FF7833">HIPÓTESIS FUNDAMENTAL: MÉTRICA</div>
    <h3>Desigualdad triangular</h3>
    <div class="formula" style="font-size:20px;padding:10px">c(u, w) ≤ c(u, v) + c(v, w)</div>
    <p>Ir directo de <b>u</b> a <b>w</b> nunca cuesta más que pasar por un punto intermedio <b>v</b> (se cumple automáticamente en distancias euclidianas y caminos mínimos en grafos).</p>
    <p class="small" style="margin-top:8px;color:#FFD4BF"><b>Teorema (Sahni &amp; Gonzalez):</b> sin esta condición, ningún algoritmo polinomial aproxima TSP por constante alguna, salvo que P = NP.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 3 · TSP Métrico</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Bloque 3 · TSP Métrico" data-title="Algoritmo 2-aproximado basado en MST" data-time="6:25–7:05" data-note="Mostrar lo limpio que es el algoritmo: reutiliza un problema de clase P (MST de Prim en O(V^2)) y lo transforma en ciclo hamiltoniano via preorden + cierre en la raíz.">
<div class="top"><span>Bloque 3 · TSP Métrico</span><span class="pill">MST + Preorden · O(V²)</span></div>
<div class="body">
<h2>Algoritmo <span class="acc">basado en MST</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">TRES ETAPAS</div>
<pre>1. Seleccionar un vértice raíz r ∈ V.
2. Construir el Árbol de Expansión Mínima T
   del grafo completo usando Prim en O(V²).
3. Recorrer T en preorden (DFS desde r):
     H = [v₀, v₁, ..., vₙ₋₁]
   y cerrar el ciclo regresando a r = v₀.
   (Al no repetir vértices, se toman atajos
    directos entre nodos no adyacentes en T).</pre>
    <p class="small" style="margin-top:10px"><b>Complejidad:</b> Prim sobre matriz de distancias cuesta <b>O(V²)</b> (óptimo para grafo completo con E = Θ(V²)) y el DFS en preorden cuesta <b>O(V)</b>.</p>
  </div>
  <div class="codebox">
    <div class="tag" style="color:#5EEAD4">IMPLEMENTACIÓN REAL · tsp_metrico.py</div>
<pre><span class="kw">def</span> <span class="fn">tsp_2approx</span>(dist, raiz=0):
    <span class="cm"># 1-2. MST minimo con Prim en O(V^2)</span>
    adj, aristas_mst, costo_mst = prim_mst(dist, raiz)

    <span class="cm"># 3. Recorrido DFS en preorden (con atajos)</span>
    tour = recorrido_preorden(adj, raiz)
    costo_tour = costo_ciclo(tour, dist)

    <span class="kw">return</span> {{
        <span class="cm">"tour"</span>: tour,
        <span class="cm">"costo_tour"</span>: costo_tour,
        <span class="cm">"costo_mst"</span>: costo_mst,
        <span class="cm">"costo_doble_arbol"</span>: 2.0 * costo_mst,
    }}</pre>
    <p class="small" style="margin-top:10px;color:#DCE6FA">Devolver <code>c(T)</code> y <code>2·c(T)</code> permite verificar en cada corrida toda la cadena de desigualdades.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 3 · TSP Métrico</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Bloque 3 · TSP Métrico" data-title="Simulación paso a paso: TSP Métrico" data-time="7:05–7:50" data-note="Recorrer los 4 botones: 1) MST real con Prim c(T)=13.3, 2) Recorrido doble W (ida y vuelta = 26.6), 3) Preorden 1-2-3-4-5-1 con atajos (21.5 <= 26.6), 4) Óptimo H* (17.3), verificando c(T)<=c(H*)<=c(H)<=2c(T)<=2c(H*) y razón 1.24 <= 2.0.">
<div class="top"><span>Bloque 3 · TSP Métrico</span><span class="pill hot">Demo interactiva</span></div>
<div class="body">
<div class="g2c">
<div>
  <h2>Paso a <span class="acc">paso</span></h2>
  <p class="lead">5 ciudades euclidianas (distancias exactas a escala). Observa cómo el recorrido doble del MST se acorta mediante <b>atajos métricos</b>.</p>
  <div class="card" style="margin-top:14px">
    <div class="tag">VERIFICACIÓN NUMÉRICA EXACTA</div>
    <ul>
      <li><b>1. MST T (Prim):</b> c(T) = 3.3+3.3+3.3+3.4 = <b>13.3</b></li>
      <li><b>2. Doble W:</b> 1→2→3→2→1→4→5→4→1, c(W) = <b>26.6</b></li>
      <li><b>3. Preorden H:</b> 1→2→3→4→5→1 (atajo 3→4: 5.3 ≤ 9.9), c(H) = <b>21.5</b></li>
      <li><b>4. Óptimo H*:</b> 1→2→3→5→4→1, c(H*) = <b>17.3</b> (razón <b>1.24 ≤ 2</b>)</li>
    </ul>
  </div>
</div>
<div class="stage">
<div class="lbl" id="tss">Etapa 1: Árbol de expansión mínima T (c(T) = 13.3)</div>
<svg viewBox="0 0 430 275">
  <!-- MST edges -->
  <g id="ts-mst" stroke="#FFFFFF" stroke-width="3.5">
    <line x1="85" y1="138" x2="185" y2="50"/><line x1="85" y1="138" x2="185" y2="226"/>
    <line x1="185" y1="50" x2="315" y2="58"/><line x1="185" y1="226" x2="320" y2="218"/>
  </g>
  <!-- Edge weights -->
  <g font-family="Consolas,monospace" font-size="11" fill="#DCE6FA" font-weight="bold">
    <text x="118" y="84">3.3</text><text x="118" y="200">3.3</text>
    <text x="248" y="42">3.3</text><text x="252" y="242">3.4</text>
  </g>
  <!-- Double walk W (dashed cyan offset) -->
  <g id="ts-walk" opacity="0" fill="none" stroke="#5EEAD4" stroke-width="2.5" stroke-dasharray="5 4">
    <path d="M88 128 L182 42 L315 50 L315 66 L188 58 L98 138 L188 218 L320 210 L320 226 L182 234 L82 146"/>
  </g>
  <!-- Preorder tour H (orange) -->
  <g id="ts-tour" opacity="0">
    <path d="M85 138 L185 50 L315 58 L185 226 L320 218 Z" fill="rgba(255,77,0,.14)" stroke="#FF7833" stroke-width="3.8" stroke-dasharray="8 5"/>
    <text x="262" y="138" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#FF7833">atajo 3→4 (5.3)</text>
    <text x="195" y="170" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#FF7833">atajo 5→1 (6.2)</text>
  </g>
  <!-- Optimal tour H* (green) -->
  <g id="ts-opt" opacity="0">
    <path d="M85 138 L185 50 L315 58 L320 218 L185 226 Z" fill="rgba(94,234,212,.14)" stroke="#5EEAD4" stroke-width="4"/>
    <text x="334" y="142" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#5EEAD4">3→5 (4.0)</text>
  </g>
  <!-- Nodes -->
  <g font-family="Consolas,monospace" font-weight="bold" fill="#fff" text-anchor="middle" stroke="#fff" stroke-width="2.5">
    <circle cx="85" cy="138" r="20" fill="#FF4D00"/><circle cx="185" cy="50" r="18" fill="#072670"/><circle cx="315" cy="58" r="18" fill="#072670"/><circle cx="185" cy="226" r="18" fill="#072670"/><circle cx="320" cy="218" r="18" fill="#072670"/>
    <g stroke="none"><text x="85" y="143">1</text><text x="185" y="55">2</text><text x="315" y="63">3</text><text x="185" y="231">4</text><text x="320" y="223">5</text></g>
  </g>
</svg>
<div class="ctrls">
  <button class="btn on" data-ts="0">1. MST (13.3)</button>
  <button class="btn" data-ts="1">2. Doble W (26.6)</button>
  <button class="btn" data-ts="2">3. Preorden H (21.5)</button>
  <button class="btn" data-ts="3">4. Óptimo H* (17.3)</button>
</div>
</div>
</div>
</div>
<div class="top bot"><span>Bloque 3 · TSP Métrico</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 3 · TSP Métrico" data-title="Demostración formal: c(H) ≤ 2c(H*)" data-time="7:50–8:30" data-note="Segunda demostración obligatoria del enunciado. Señalar los 3 eslabones de la cadena: c(T) <= c(H*) por optimalidad del MST, c(W) = 2c(T) por recorrido completo, y c(H) <= c(W) por desigualdad triangular.">
<div class="top"><span>Bloque 3 · TSP Métrico</span><span class="pill">Teorema de aproximación</span></div>
<div class="body">
<h2>Demostración: <span class="acc">c(H) ≤ 2 · c(H*)</span></h2>
<div class="formula">c(H) ≤ c(W) = 2 · c(T) ≤ 2 · c(H*) &nbsp;⟹&nbsp; c(H) / c(H*) ≤ 2</div>
<div class="g3">
  <div class="card">
    <div class="tag">ESLABÓN 1 · COTA INFERIOR</div>
    <h3>c(T) ≤ c(H*)</h3>
    <p>Sea <b>H*</b> el ciclo óptimo. Si eliminamos cualquiera de sus aristas (con peso ≥ 0), obtenemos un <b>árbol de expansión</b> de costo ≤ c(H*).</p>
    <p style="margin-top:8px">Como <b>T</b> es el árbol de expansión <i>mínima</i>, necesariamente <b>c(T) ≤ c(H*)</b>.</p>
  </div>
  <div class="card">
    <div class="tag">ESLABÓN 2 · RECORRIDO COMPLETO</div>
    <h3>c(W) = 2 · c(T)</h3>
    <p>El recorrido completo <b>W</b> del árbol T (equivalente a duplicar cada arista para formar un multigrafo euleriano) atraviesa cada arista de T exactamente <b>dos veces</b> (ida y vuelta).</p>
    <p style="margin-top:8px">Por lo tanto, <b>c(W) = 2 · c(T)</b>.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">ESLABÓN 3 · ATAJOS MÉTRICOS</div>
    <h3>c(H) ≤ c(W)</h3>
    <p>El preorden <b>H</b> se obtiene borrando de W toda aparición repetida de un vértice, reemplazando subcaminos <code>u → ... → w</code> por la arista directa <code>(u, w)</code>.</p>
    <p style="margin-top:8px;color:#FF7833"><b>Por desigualdad triangular:</b> ningún atajo aumenta el costo ⇒ <b>c(H) ≤ c(W) ≤ 2·c(H*)</b>.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 3 · TSP Métrico</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 3 · TSP Métrico" data-title="Límites del TSP: sin métrica, caso ajustado y Christofides" data-time="8:30–9:05" data-note="Mostrar con números reales de nuestros experimentos qué ocurre si se viola la desigualdad triangular (244.68x), que nuestra familia métrica ajustada llega a 1.978, y mencionar Christofides (1.5-aprox) para mostrar dominio del tema.">
<div class="top"><span>Bloque 3 · TSP Métrico</span><span class="pill">Frontera teórica</span></div>
<div class="body">
<h2>Límites: <span class="acc">no métrico</span>, caso ajustado y <span class="acc">1.5×</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">SIN DESIGUALDAD TRIANGULAR (n = 4)</div>
    <h3>La cota 2 se rompe sin límite</h3>
    <p class="small" style="margin-bottom:10px">Si un atajo cuesta <b>M ≫ 1</b> violando c(1,2) ≤ c(1,0)+c(0,2)=2, el preorden cae en el atajo caro:</p>
    <table>
      <thead><tr><th>Peso atajo M</th><th>c(H*)</th><th>c(H) 2-aprox</th><th>Razón real</th></tr></thead>
      <tbody>
        {tabla_no_metrico_html(datos)}
      </tbody>
    </table>
    <p class="small" style="margin-top:10px"><b>¿Se puede mejorar ρ = 2 en TSP métrico?</b> Sí: el algoritmo de <b>Christofides (1976)</b> logra <b>ρ = 1.5</b> emparejando vértices de grado impar del MST con un <i>matching</i> de peso mínimo.</p>
  </div>
  <div class="card">
    <div class="tag">CASO AJUSTADO MÉTRICO · c(H)/c(H*) ≈ 2 − 2/n</div>
    <h3>La cota 2 se acerca asintóticamente</h3>
    <p class="small" style="margin-bottom:10px">Métrica de estrella con aristas óptimas permutadas de peso 1+ε (cumple desigualdad triangular):</p>
    <table>
      <thead><tr><th>n</th><th>c(H*)</th><th>c(H)</th><th>Razón</th><th>Verificación</th></tr></thead>
      <tbody>
        {tabla_tsp_tight_html(datos)}
      </tbody>
    </table>
    <p class="small" style="margin-top:8px">Converge a <b>2.000</b> al crecer n, confirmando que el análisis del algoritmo MST+preorden es ajustado.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 3 · TSP Métrico</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== BLOQUE 4: IMPLEMENTACIÓN Y EXPERIMENTOS ==================== -->

<section class="slide cream" data-block="Bloque 4 · Experimentos" data-title="Implementación propia y diseño experimental" data-time="9:05–9:40" data-note="Explicar la implementación 100% propia en Python puro (sin librerías externas), las fuerzas brutas exactas y los asserts que garantizan validez en cada una de las 371 instancias.">
<div class="top"><span>Bloque 4 · Implementación y Resultados</span><span class="pill">Python {datos['meta']['python']} · Reproducible</span></div>
<div class="body">
<h2>Implementación y <span class="acc">fuerza bruta</span></h2>
<div class="g3">
  <div class="card">
    <div class="tag">VERTEX COVER · O(2ⁿ · E)</div>
    <h3>Fuerza Bruta con Bitmasks</h3>
    <ul>
      <li>Evalúa los <b>2ⁿ</b> subconjuntos con máscaras de bits y poda por tamaño actual.</li>
      <li>Probado en <b>195 grafos</b> aleatorios G(n, 0.35), <b>n = 4..20</b> (hasta 1,048,576 subconjuntos).</li>
      <li>Verificador O(E) en cada ensayo.</li>
    </ul>
  </div>
  <div class="card">
    <div class="tag">TSP MÉTRICO · O((n−1)!/2)</div>
    <h3>Permutaciones Únicas</h3>
    <ul>
      <li>Fija la ciudad 0 y aprovecha la simetría de ciclo (<code>perm[0] &lt; perm[-1]</code>).</li>
      <li>Probado en <b>176 instancias</b> euclidianas 2D en [0,100]², <b>n = 4..11</b> (hasta 1.81M recorridos).</li>
      <li>Verifica desigualdad triangular y <code>c(T) ≤ c(H*) ≤ c(H) ≤ 2c(T)</code>.</li>
    </ul>
  </div>
  <div class="card darkcard">
    <div class="tag">ARQUITECTURA DEL PROYECTO</div>
    <h3>Módulos Reproducibles</h3>
    <ul>
      <li><code>vertex_cover.py</code> — 2-aprox, FB, casos límite</li>
      <li><code>tsp_metrico.py</code> — Prim, preorden, FB, límites</li>
      <li><code>experimentos.py</code> — semillas fijas (42, 142, 999)</li>
      <li><code>generar_graficas.py</code> — SVGs desde JSON real</li>
      <li><code>demo.py</code> — ejecución en vivo (&lt; 1 s)</li>
    </ul>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 4 · Experimentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 4 · Experimentos" data-title="Tablas de resultados experimentales reales" data-time="9:40–10:10" data-note="Resaltar que todos los datos son medidos en esta máquina. Señalar que en ninguna de las 371 instancias se superó 2.0 y que la diferencia de tiempo explota en los últimos valores de n.">
<div class="top"><span>Bloque 4 · Implementación y Resultados</span><span class="pill hot">Datos reales medidos</span></div>
<div class="body">
<h2>Resultados <span class="acc">experimentales</span></h2>
<div class="g2">
  <div class="card" style="padding:14px">
    <div class="tag">VERTEX COVER · G(n, 0.35) · 195 INSTANCIAS</div>
    <table>
      <thead><tr><th>n</th><th>#</th><th>|C*|</th><th>|C|</th><th>Raz. med</th><th>Máx</th><th>FB (ms)</th><th>2-apx (ms)</th></tr></thead>
      <tbody>
        {tabla_vc_html(datos)}
      </tbody>
    </table>
  </div>
  <div class="card" style="padding:14px">
    <div class="tag">TSP MÉTRICO EUCLIDIANO 2D · 176 INSTANCIAS</div>
    <table>
      <thead><tr><th>n</th><th>#</th><th>c(H*)</th><th>c(H)</th><th>Raz. med</th><th>Máx</th><th>FB (ms)</th><th>2-apx (ms)</th></tr></thead>
      <tbody>
        {tabla_tsp_html(datos)}
      </tbody>
    </table>
    <p class="small" style="margin-top:10px"><b>Nota:</b> En TSP con n = 12, (11!/2) ≈ 19.9M ciclos tomaría ~16 s por instancia; por eso la fuerza bruta pura se acota honestamente hasta n = 11.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Bloque 4 · Experimentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 4 · Experimentos" data-title="Gráfica 1: Razón obtenida vs n" data-time="10:10–10:40" data-note="Explicar la gráfica: la línea naranja punteada marca rho = 2.0. En VC la media baja de 1.78 a 1.36 al crecer la densidad de aristas (con máximo exacto 2.00 en grafos chicos); en TSP euclidiano la media ronda 1.03–1.19 (máx 1.50).">
<div class="top"><span>Bloque 4 · Gráficas Experimentales</span><span class="pill">Gráfica 1 / 4</span></div>
<div class="body">
<h2>Razón obtenida <span class="acc">vs. n</span></h2>
<div class="chartstage">
  {svg_razon}
</div>
<div class="kpi-strip">
  <div class="kbox"><div class="knum">{vc_max_all:.3f} ≤ 2</div><div class="ktxt">Máximo observado VC (195 grafos)</div></div>
  <div class="kbox"><div class="knum">{tsp_max_all:.3f} ≤ 2</div><div class="ktxt">Máximo observado TSP (176 inst.)</div></div>
  <div class="kbox"><div class="knum">0 / {total_inst}</div><div class="ktxt">Violaciones de la cota ρ = 2</div></div>
</div>
</div>
<div class="top bot"><span>Bloque 4 · Experimentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 4 · Experimentos" data-title="Gráfica 2: Tiempo vs n (escala log)" data-time="10:40–11:05" data-note="Justificar el uso de escala logarítmica: permite ver 4 órdenes de magnitud a la vez y distingue visualmente 2^n (recta) de (n-1)!/2 (curva que acelera hacia arriba).">
<div class="top"><span>Bloque 4 · Gráficas Experimentales</span><span class="pill">Gráfica 2 / 4</span></div>
<div class="body">
<h2>Tiempo de ejecución <span class="acc">vs. n</span></h2>
<div class="chartstage">
  {svg_tiempo}
</div>
<div class="kpi-strip">
  <div class="kbox"><div class="knum">{vc_speedup:,.0f}×</div><div class="ktxt">Aceleración VC en n = 20</div></div>
  <div class="kbox"><div class="knum">{tsp_speedup:,.0f}×</div><div class="ktxt">Aceleración TSP en n = 11</div></div>
  <div class="kbox"><div class="knum">&lt; 0.04 ms</div><div class="ktxt">2-aprox en todas las inst. pequeñas</div></div>
</div>
</div>
<div class="top bot"><span>Bloque 4 · Experimentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 4 · Experimentos" data-title="Gráfica 3: Escalabilidad polinomial (n grande)" data-time="11:05–11:25" data-note="Mostrar que donde fuerza bruta tardaría más que la edad del universo, nuestras 2-aproximaciones resuelven en milisegundos. Destacar que en TSP n=1000, c(H)/c(T) = 1.56 certifica a posteriori que la solución está dentro de 1.56x del óptimo.">
<div class="top"><span>Bloque 4 · Gráficas Experimentales</span><span class="pill">Gráfica 3 / 4</span></div>
<div class="body">
<h2>Escalabilidad <span class="acc">polinomial</span> (n grande)</h2>
<div class="chartstage">
  {svg_escala}
</div>
<div class="kpi-strip">
  <div class="kbox"><div class="knum">{vc_4000_ms:.2f} ms</div><div class="ktxt">VC 2-aprox con n = 4,000 (16k aristas)</div></div>
  <div class="kbox"><div class="knum">{tsp_1000_ms:.1f} ms</div><div class="ktxt">TSP 2-aprox con n = 1,000 ciudades</div></div>
  <div class="kbox"><div class="knum">≤ {tsp_1000_mst:.2f}×</div><div class="ktxt">Cota certificada c(H)/c(T) en n=1000</div></div>
</div>
</div>
<div class="top bot"><span>Bloque 4 · Experimentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Bloque 4 · Experimentos" data-title="Gráfica 4: Casos ajustados y contraejemplo Greedy" data-time="11:25–11:40" data-note="Cierre visual potente: a la izquierda TSP métrico sí se aproxima asintóticamente a 2.0 en el caso adversario; a la derecha la heurística greedy por mayor grado cruza 2.0 y llega a 3.14x mientras la 2-aprox jamás pasa de 2.">
<div class="top"><span>Bloque 4 · Gráficas Experimentales</span><span class="pill">Gráfica 4 / 4</span></div>
<div class="body">
<h2>Casos ajustados y <span class="acc">garantía vs. heurística</span></h2>
<div class="chartstage">
  {svg_casos}
</div>
<p class="small" style="text-align:center"><b>Lección clave:</b> una heurística puede fallar sin límite en casos adversarios, pero una <b>2-aproximación</b> protege el peor caso con respaldo matemático.</p>
</div>
<div class="top bot"><span>Bloque 4 · Experimentos</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Bloque 4 · Conclusiones" data-title="Síntesis comparativa y conclusiones" data-time="11:40–12:00" data-note="Cerrar resumiendo la tabla comparativa y ofreciendo ejecutar 'python3 demo.py' si el docente desea ver la corrida en vivo durante los 3 minutos de preguntas.">
<div class="top"><span>Bloque 4 · Cierre</span><span class="badge">Conclusiones</span></div>
<div class="body">
<h2>Síntesis y <span class="acc">conclusiones</span></h2>
<div class="card" style="padding:14px">
  <table>
    <thead>
      <tr><th>Dimensión</th><th>Vertex Cover</th><th>TSP Métrico</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Fuerza bruta exacta</b></td><td>O(2ⁿ · E) · n=20 → {vc_last['tiempo_fb_ms']:.1f} ms</td><td>O((n−1)!/2) · n=11 → {tsp_last['tiempo_fb_ms']:.1f} ms</td></tr>
      <tr><td><b>Algoritmo 2-aprox</b></td><td>Arista arbitraria + borrar incidentes · <b>O(V + E)</b></td><td>MST (Prim) + preorden con atajos · <b>O(V²)</b></td></tr>
      <tr><td><b>Cota inferior usada</b></td><td>Matching maximal A: |C*| ≥ |A|</td><td>MST mínimo T: c(H*) ≥ c(T)</td></tr>
      <tr><td><b>Razón media / máx real</b></td><td>1.34 – 1.78 / máx <b>2.000</b> (195 inst.)</td><td>1.03 – 1.19 / máx <b>1.498</b> (176 inst.)</td></tr>
      <tr><td><b>Caso ajustado / límite</b></td><td>Matching k·K₂ o estrella → <b>2.000</b> exacto</td><td>Estrella permutada → <b>1.978</b> (n=100)</td></tr>
      <tr><td><b>Mejor cota conocida</b></td><td>2 − o(1) (conjetura UGC: difícil mejorar 2)</td><td>Christofides <b>1.5</b> (y 1.5 − ε reciente, 2021)</td></tr>
    </tbody>
  </table>
</div>
<div class="g3">
  <div class="card"><div class="tag">1. RIGOR</div><p>Demostramos <b>ρ ≤ 2</b> en ambos problemas apoyándonos en cotas inferiores polinomiales (A y T).</p></div>
  <div class="card"><div class="tag">2. PRÁCTICA</div><p>En instancias aleatorias la razón real suele ser mucho mejor que 2, pero los casos ajustados prueban que la cota es exacta.</p></div>
  <div class="card" style="border-color:#FF7833"><div class="tag" style="color:#FF7833">3. DEMO EN VIVO</div><p>Todo es verificable en 1 segundo ejecutando:<br><code>python3 demo.py</code></p></div>
</div>
</div>
<div class="top bot"><span>¿Preguntas? · 3 min Q&amp;A</span><span class="counter navhint"></span></div>
</section>

</div>
<div class="bar" id="bar"></div>

<!-- Cajón de notas del expositor (tecla N) -->
<div class="notes-drawer" id="notesDrawer">
  <div class="notes-head"><span id="notesMeta"></span><span>Presiona N para ocultar</span></div>
  <div id="notesBody"></div>
</div>

<!-- Índice rápido de diapositivas (tecla G o clic en el contador) -->
<div class="overview" id="overview">
  <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,.3);padding-bottom:10px">
    <strong style="font-family:'Arial Black',Impact,sans-serif;font-size:24px;text-transform:uppercase">Índice de diapositivas (21 slides · 12 min)</strong>
    <button class="btn" id="closeOv">Cerrar (G / Esc)</button>
  </div>
  <div class="ov-grid" id="ovGrid"></div>
</div>

<script>
const slides = Array.from(document.querySelectorAll('.slide'));
const bar = document.getElementById('bar');
const notesDrawer = document.getElementById('notesDrawer');
const notesMeta = document.getElementById('notesMeta');
const notesBody = document.getElementById('notesBody');
const overview = document.getElementById('overview');
const ovGrid = document.getElementById('ovGrid');
let cur = 0;

// Numeración automática y construcción del índice
const total = slides.length;
const pad = n => String(n).padStart(2, '0');
slides.forEach((s, idx) => {{
  const c = s.querySelector('.counter');
  if (c) c.textContent = `${{pad(idx + 1)}} / ${{pad(total)}}`;
  const item = document.createElement('div');
  item.className = 'ov-item';
  item.innerHTML = `<div class="ov-n">${{pad(idx + 1)}} · ${{s.dataset.time || ''}}</div><div class="ov-t">${{s.dataset.title || ''}}</div><div class="ov-b">${{s.dataset.block || ''}}</div>`;
  item.addEventListener('click', () => {{ show(idx); overview.classList.remove('open'); }});
  ovGrid.appendChild(item);
}});

function show(i) {{
  cur = Math.max(0, Math.min(total - 1, i));
  slides.forEach((s, k) => s.classList.toggle('active', k === cur));
  bar.style.width = ((cur + 1) / total * 100) + '%';
  const s = slides[cur];
  notesMeta.textContent = `Slide ${{pad(cur + 1)}}/${{pad(total)}} · ${{s.dataset.block || ''}} · Tiempo sugerido: ${{s.dataset.time || ''}}`;
  notesBody.textContent = s.dataset.note || '';
  Array.from(ovGrid.children).forEach((el, k) => el.classList.toggle('cur', k === cur));
}}

document.addEventListener('keydown', e => {{
  if (e.key === 'Escape') {{ overview.classList.remove('open'); notesDrawer.classList.remove('open'); return; }}
  if (e.key === 'g' || e.key === 'G') {{ overview.classList.toggle('open'); return; }}
  if (e.key === 'n' || e.key === 'N') {{ notesDrawer.classList.toggle('open'); return; }}
  if (overview.classList.contains('open')) return;
  if (['ArrowRight', ' ', 'PageDown'].includes(e.key)) show(cur + 1);
  if (['ArrowLeft', 'PageUp'].includes(e.key)) show(cur - 1);
  if (e.key === 'Home') show(0);
  if (e.key === 'End') show(total - 1);
  if (e.key === 'f' || e.key === 'F') {{
    document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
  }}
}});

document.getElementById('closeOv').addEventListener('click', () => overview.classList.remove('open'));
document.querySelectorAll('.counter').forEach(el => el.addEventListener('click', e => {{
  e.stopPropagation();
  overview.classList.toggle('open');
}}));

document.addEventListener('click', e => {{
  if (overview.classList.contains('open')) return;
  if (e.target.closest('.btn, .notes-drawer, .counter')) return;
  show(e.clientX > innerWidth / 2 ? cur + 1 : cur - 1);
}});

show(0);

// ---- Demo interactiva 1: Vertex Cover ----
const E = ['e-ab','e-ac','e-bc','e-bd','e-be','e-cd','e-ef'];
const N = ['a','b','c','d','e','f'];
const dim = 'rgba(255,255,255,.12)', norm = 'rgba(255,255,255,.42)';
function setE(ids, c, w) {{
  ids.forEach(i => {{ const l = document.getElementById(i); l.setAttribute('stroke', c); l.setAttribute('stroke-width', w || 3); }});
}}
function setN(ids, c) {{
  ids.forEach(i => document.querySelector('#n-' + i + ' circle').setAttribute('fill', c));
}}
const vcText = [
  'Grafo original: 6 vértices, 7 aristas',
  'Paso 1: arista (B, C) → C = {{B, C}}; se borran 5 aristas incidentes',
  'Paso 2: queda (E, F) → C = {{B, C, E, F}}; ya no quedan aristas',
  '2-Aproximación: |C| = 4 = 2|A| (razón 4/3 = 1.333 ≤ 2.0)',
  'Óptimo exacto C* = {{B, C, E}} (|C*| = 3): cubre las 7 aristas'
];
document.querySelectorAll('[data-vc]').forEach(b => b.addEventListener('click', () => {{
  const s = +b.dataset.vc;
  b.parentElement.querySelectorAll('.btn').forEach(x => x.classList.toggle('on', x === b));
  setE(E, norm); setN(N, '#072670');
  document.getElementById('vcs').textContent = vcText[s];
  if (s === 1) {{ setE(['e-ab','e-ac','e-bd','e-be','e-cd'], dim); setE(['e-bc'], '#FF7833', 5.5); setN(['b','c'], '#FF4D00'); }}
  if (s === 2) {{ setE(['e-ab','e-ac','e-bc','e-bd','e-be','e-cd'], dim); setE(['e-ef'], '#FF7833', 5.5); setN(['b','c','e','f'], '#FF4D00'); }}
  if (s === 3) {{ setE(E, 'rgba(255,255,255,.26)', 3); setE(['e-bc','e-ef'], '#FF7833', 4.5); setN(['b','c','e','f'], '#FF4D00'); }}
  if (s === 4) {{ setE(E, 'rgba(94,234,212,.55)', 3); setN(['b','c','e'], '#0D9488'); }}
}}));

// ---- Demo interactiva 2: TSP Métrico ----
const tsLabels = [
  'Etapa 1: Árbol de expansión mínima T (c(T) = 13.3)',
  'Etapa 2: Recorrido completo doble W ida y vuelta (c(W) = 2·c(T) = 26.6)',
  'Etapa 3: Preorden H con atajos métricos 3→4 y 5→1 (c(H) = 21.5 ≤ 26.6)',
  'Etapa 4: Ciclo óptimo H* = 1→2→3→5→4→1 (c(H*) = 17.3 · razón = 1.24 ≤ 2)'
];
document.querySelectorAll('[data-ts]').forEach(b => b.addEventListener('click', () => {{
  const s = +b.dataset.ts;
  b.parentElement.querySelectorAll('.btn').forEach(x => x.classList.toggle('on', x === b));
  document.getElementById('ts-walk').setAttribute('opacity', s === 1 ? 1 : 0);
  document.getElementById('ts-tour').setAttribute('opacity', s === 2 ? 1 : 0);
  document.getElementById('ts-opt').setAttribute('opacity', s === 3 ? 1 : 0);
  document.getElementById('ts-mst').setAttribute('opacity', s === 3 ? 0.28 : 1);
  document.getElementById('tss').textContent = tsLabels[s];
}}));
</script>
</body>
</html>
"""
    return html


def main() -> None:
    if not RES_FILE.exists():
        raise FileNotFoundError(f"Falta {RES_FILE}. Ejecuta experimentos.py primero.")
    datos = json.loads(RES_FILE.read_text(encoding="utf-8"))
    html = construir_html(datos)
    OUT_INDEX.write_text(html, encoding="utf-8")
    OUT_HTML.write_text(html, encoding="utf-8")
    n_slides = html.count('<section class="slide')
    print(f"Presentacion generada: {OUT_INDEX} y {OUT_HTML} ({n_slides} diapositivas, {len(html):,} bytes)")


if __name__ == "__main__":
    main()
