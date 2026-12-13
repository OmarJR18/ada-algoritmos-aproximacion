"""
Construye la presentación HTML autocontenida compacta (16 diapositivas, 6 integrantes)
en index.html y aproximacion_P_NP.html a partir de:
  - resultados/resultados.json
  - graficas/razon_vs_n.svg y graficas/tiempo_vs_n.svg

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


def cargar_svg(nombre: str) -> str:
    texto = (GRAF_DIR / nombre).read_text(encoding="utf-8")
    return re.sub(r'\s+width="[^"]+"\s+height="[^"]+"', "", texto, count=1).strip()


def construir_html(datos: Dict[str, Any]) -> str:
    svg_razon = cargar_svg("razon_vs_n.svg")
    svg_tiempo = cargar_svg("tiempo_vs_n.svg")

    vc = datos["vc"]
    tsp = datos["tsp"]
    vc_last = vc[-1]
    tsp_last = tsp[-1]
    vc_total = sum(f["ensayos"] for f in vc)
    tsp_total = sum(f["ensayos"] for f in tsp)
    total_inst = vc_total + tsp_total
    vc_max = max(f["razon_max"] for f in vc)
    tsp_max = max(f["razon_max"] for f in tsp)
    vc_speedup = vc_last["tiempo_fb_ms"] / vc_last["tiempo_apx_ms"]
    tsp_speedup = tsp_last["tiempo_fb_ms"] / tsp_last["tiempo_apx_ms"]

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Algoritmos de Aproximación: Vertex Cover y TSP Métrico</title>
<style>
:root{{
  --cobalt:#0A369D;--dark:#072670;--cream:#F6F4EC;--ink:#111827;--muted:#4B5563;
  --accent:#FF4D00;--teal:#0D9488;--gl:rgba(255,255,255,.11);--gd:rgba(17,24,39,.08);
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;background:#000;overflow:hidden;user-select:none}}
.deck{{width:100vw;height:100vh;position:relative}}
.slide{{
  position:absolute;inset:0;padding:30px 54px 24px;display:flex;flex-direction:column;
  opacity:0;visibility:hidden;pointer-events:none;overflow:hidden;transform:translateX(22px);
  transition:opacity .4s cubic-bezier(.16,1,.3,1),transform .4s cubic-bezier(.16,1,.3,1),visibility 0s linear .4s
}}
.slide.active{{opacity:1;visibility:visible;pointer-events:auto;transform:none;transition-delay:0s}}
.slide.active .body>*{{animation:up .48s cubic-bezier(.16,1,.3,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@media(prefers-reduced-motion:reduce){{.slide,.slide.active .body>*{{animation:none!important;transition-duration:.01ms!important}}}}

.blue{{background-color:var(--cobalt);background-image:linear-gradient(to right,var(--gl) 1px,transparent 1px),linear-gradient(to bottom,var(--gl) 1px,transparent 1px);background-size:64px 64px;color:#fff}}
.cream{{background-color:var(--cream);background-image:linear-gradient(to right,var(--gd) 1px,transparent 1px),linear-gradient(to bottom,var(--gd) 1px,transparent 1px);background-size:64px 64px;color:var(--ink)}}

.top{{display:flex;justify-content:space-between;align-items:center;font-family:Consolas,Menlo,monospace;font-size:12px;letter-spacing:.08em;text-transform:uppercase;border-bottom:1px solid currentColor;padding-bottom:8px;opacity:.88;flex-shrink:0}}
.bot{{border-bottom:0;border-top:1px solid currentColor;padding:8px 0 0;margin-top:8px}}
.body{{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0;gap:14px;padding:10px 0}}

h1,h2{{font-family:'Arial Black',Impact,sans-serif;font-weight:900;text-transform:uppercase;letter-spacing:-.03em;line-height:.96}}
h2{{font-size:clamp(28px,4vw,54px);margin-bottom:4px}}
.acc{{color:var(--accent)}}.blue .acc{{color:#FF7833}}
.lead{{font-size:clamp(15px,1.55vw,21px);line-height:1.5;max-width:960px;opacity:.94}}
.small{{font-size:clamp(13px,1.15vw,16px);line-height:1.45;opacity:.9}}

.g2{{display:grid;grid-template-columns:1fr 1fr;gap:26px;align-items:stretch}}
.g2c{{display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:center}}
.g3{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;align-items:stretch}}

.card{{border:1.5px solid currentColor;padding:20px 22px;display:flex;flex-direction:column;justify-content:flex-start;transition:transform .3s ease,box-shadow .3s ease}}
.blue .card{{background:rgba(7,38,112,.62)}}
.cream .card{{background:rgba(255,255,255,.84)}}
.card.darkcard{{background:#111827!important;color:#F6F4EC!important;border-color:#111827}}
.card.darkcard .tag{{color:#FF7833}}
.slide.active .card:hover{{transform:translateY(-3px);box-shadow:10px 12px 0 rgba(17,24,39,.11)}}
.card h3{{font-size:clamp(16px,1.5vw,21px);font-weight:800;text-transform:uppercase;letter-spacing:-.02em;margin-bottom:9px}}
.card p,.card li{{font-size:clamp(14.5px,1.3vw,18px);line-height:1.48}}
.card ul{{padding-left:18px}}
.card li+li{{margin-top:6px}}

.tag{{font-family:Consolas,Menlo,monospace;font-size:11.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;margin-bottom:8px;opacity:.84}}
.pill{{display:inline-block;border:1px solid currentColor;padding:2px 10px;font-family:Consolas,Menlo,monospace;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}}
.pill.hot{{background:var(--accent);border-color:var(--accent);color:#fff}}
.badge{{border:1px solid currentColor;padding:2px 10px;font-weight:700}}

.formula{{font-family:Consolas,Menlo,monospace;font-size:clamp(18px,2.4vw,32px);font-weight:700;padding:16px 22px;border:2px solid currentColor;text-align:center;margin:6px 0}}
.blue .formula{{background:rgba(6,28,84,.5)}}
.cream .formula{{background:#fff}}

pre{{font-family:Consolas,Menlo,monospace;font-size:clamp(12px,1.15vw,16px);line-height:1.55;white-space:pre-wrap}}
.codebox{{background:#0B132B;color:#E5E7EB;border:1.5px solid rgba(255,255,255,.3);padding:16px 18px}}
.cream .codebox{{border-color:var(--ink)}}
.codebox .kw{{color:#FF7833;font-weight:700}}.codebox .cm{{color:#93B0E8}}.codebox .fn{{color:#5EEAD4;font-weight:700}}

.stage{{border:1.5px solid currentColor;padding:16px;display:flex;flex-direction:column;align-items:center}}
.blue .stage{{background:rgba(6,28,84,.72)}}
.cream .stage{{background:#fff}}
.stage svg{{width:100%;height:auto;max-height:52vh;display:block}}
.chartstage{{border:1.5px solid var(--ink);background:#fff;padding:10px 14px;display:flex;flex-direction:column;align-items:center}}
.chartstage svg{{width:100%;height:auto;max-height:56vh;display:block}}

.lbl{{font-family:Consolas,Menlo,monospace;font-size:12px;text-transform:uppercase;letter-spacing:.06em;opacity:.9;margin-bottom:8px;text-align:center;font-weight:700}}
.ctrls{{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;justify-content:center}}
.btn{{background:transparent;color:inherit;border:1.5px solid currentColor;padding:6px 12px;font-family:Consolas,Menlo,monospace;font-size:11.5px;font-weight:700;text-transform:uppercase;cursor:pointer}}
.btn:hover,.btn.on{{background:var(--accent);border-color:var(--accent);color:#fff}}

table{{width:100%;border-collapse:collapse;font-family:Consolas,Menlo,monospace;font-size:clamp(11.5px,1.1vw,14.5px)}}
th,td{{border:1px solid currentColor;padding:7px 8px;text-align:center}}
.conclusions table{{font-size:clamp(14px,1.3vw,17px)}}
.conclusions th,.conclusions td{{padding:9px 10px}}
.conclusions .g3 .card p{{font-size:clamp(16px,1.45vw,19px);line-height:1.4}}
.conclusions .tag{{font-size:13px}}
.cream th{{background:rgba(10,54,157,.1);font-weight:800}}
.blue th{{background:rgba(255,255,255,.12);font-weight:800}}

.kpi-strip{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.kbox{{border:1.5px solid currentColor;padding:10px 14px;background:rgba(255,255,255,.82)}}
.kbox .knum{{font-family:'Arial Black',Impact,sans-serif;font-size:clamp(20px,2.2vw,30px);line-height:1.05;color:var(--accent)}}
.kbox .ktxt{{font-family:Consolas,Menlo,monospace;font-size:11px;text-transform:uppercase;margin-top:3px;opacity:.85}}

.hero{{position:relative;flex:1;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.giant{{font-family:'Arial Black',Impact,sans-serif;font-weight:900;font-size:clamp(54px,10.5vw,156px);line-height:.88;letter-spacing:-.04em;text-transform:uppercase;white-space:nowrap;z-index:2}}
.sculpt{{position:absolute;width:44vh;height:44vh;max-width:410px;max-height:410px;z-index:1;pointer-events:none;filter:drop-shadow(0 28px 36px rgba(0,0,0,.45))}}
.slide.active .sculpt{{animation:float 6s .35s ease-in-out infinite}}
@keyframes float{{0%,100%{{transform:translateY(0) rotateZ(-1.5deg)}}50%{{transform:translateY(-8px) rotateZ(1.5deg)}}}}
.caption{{position:absolute;bottom:14px;left:0;max-width:470px;font-size:14.5px;line-height:1.5;z-index:10;background:rgba(7,38,112,.86);backdrop-filter:blur(6px);padding:14px 18px;border-left:3px solid var(--accent)}}
.kpi{{position:absolute;bottom:14px;right:0;text-align:right;z-index:10}}
.kpi .num{{font-family:'Arial Black',Impact,sans-serif;font-size:clamp(36px,4.5vw,56px);line-height:1}}
.kl{{font-family:Consolas,Menlo,monospace;font-size:11px;letter-spacing:.08em;text-transform:uppercase;opacity:.85;margin-top:4px}}

.bar{{position:fixed;left:0;bottom:0;height:4px;background:var(--accent);transition:width .3s;z-index:60}}
.navhint{{cursor:pointer;text-decoration:underline dotted;text-underline-offset:3px}}
.notes-drawer{{
  position:fixed;left:50%;bottom:14px;transform:translateX(-50%);width:min(900px,92vw);
  background:rgba(17,24,39,.95);color:#F6F4EC;border:2px solid var(--accent);
  padding:14px 18px;z-index:80;display:none;font-size:13.5px;line-height:1.5
}}
.notes-drawer.open{{display:block}}
.notes-head{{display:flex;justify-content:space-between;font-family:Consolas,Menlo,monospace;font-size:11px;text-transform:uppercase;color:#FF7833;margin-bottom:6px}}
.overview{{position:fixed;inset:0;background:rgba(7,15,36,.94);z-index:90;display:none;padding:28px 40px;overflow-y:auto;color:#fff}}
.overview.open{{display:block}}
.ov-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin-top:16px}}
.ov-item{{border:1.5px solid rgba(255,255,255,.28);padding:12px 14px;cursor:pointer;background:rgba(10,54,157,.35)}}
.ov-item:hover,.ov-item.cur{{border-color:var(--accent);background:rgba(255,77,0,.22)}}
.ov-item .ov-n{{font-family:Consolas,Menlo,monospace;font-size:11px;color:#FF7833;font-weight:700}}
.ov-item .ov-t{{font-size:14px;font-weight:700;margin-top:4px}}
.ov-item .ov-b{{font-size:11px;opacity:.78;margin-top:4px;font-family:Consolas,Menlo,monospace}}
</style>
</head>
<body>
<div class="deck" id="deck">

<!-- ==================== INTEGRANTE 1 (Slides 01 - 03) ==================== -->

<section class="slide blue active" data-block="Integrante 1 · Fundamentos" data-title="Portada" data-time="0:00–0:30" data-note="Saludar, presentar el tema y explicar en una frase qué haremos: ver dos problemas difíciles (Vertex Cover y TSP métrico) y algoritmos rápidos que garantizan no pasar del doble del óptimo.">
<div class="top"><span>Análisis y Diseño de Algoritmos · Clases P y NP</span><span class="badge">2-Aproximación</span></div>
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
<div class="caption"><strong>VERTEX COVER &amp; TSP MÉTRICO</strong><br>Algoritmos polinomiales para problemas NP-completos con garantía de no superar el doble del óptimo (<span class="acc">razón ≤ 2</span>).</div>
<div class="kpi"><div class="num">≤ 2.0×</div><div class="kl">Factor de aproximación</div></div>
</div>
<div class="top bot"><span>Teclas: ←/→ avanzar · G índice · N notas · F pantalla completa</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 1 · Fundamentos" data-title="Clases P, NP y NP-completo" data-time="0:30–1:15" data-note="Explicar sencillo: P se resuelve rápido (ordenar, MST), NP se verifica rápido, y NP-completo son los más difíciles de NP (como Vertex Cover y TSP).">
<div class="top"><span>Fundamentos</span><span class="pill">Integrante 1</span></div>
<div class="body">
<h2>Clases <span class="acc">P, NP y NP-completo</span></h2>
<div class="g3">
  <div class="card">
    <div class="tag">CLASE P</div>
    <h3>Fáciles de resolver</h3>
    <p>Problemas que se resuelven en <b>tiempo polinomial O(nᵏ)</b>.</p>
    <ul style="margin-top:10px">
      <li>Ordenar una lista</li>
      <li>Camino mínimo</li>
      <li><b>Árbol de expansión mínima (MST)</b></li>
    </ul>
  </div>
  <div class="card">
    <div class="tag">CLASE NP</div>
    <h3>Fáciles de verificar</h3>
    <p>Si alguien nos da una posible solución, podemos comprobar si es válida en <b>tiempo polinomial</b>.</p>
    <p style="margin-top:10px">Todo problema de P está en NP (<b>P ⊆ NP</b>). No se sabe si P = NP.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">NP-COMPLETO</div>
    <h3>Los más difíciles de NP</h3>
    <p>No se conoce ningún algoritmo polinomial para resolverlos de forma exacta.</p>
    <p style="margin-top:10px"><b>Nuestros dos problemas:</b> Vertex Cover y TSP (en decisión son NP-completos; buscar el mínimo es NP-difícil).</p>
  </div>
</div>
</div>
<div class="top bot"><span>Fundamentos · P y NP</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 1 · Fundamentos" data-title="¿Por qué usar algoritmos de aproximación?" data-time="1:15–2:00" data-note="Contrastar fuerza bruta (exacta pero lentísima) contra aproximación (rápida y con garantía matemática <= 2 veces el óptimo). Pasar la palabra al Integrante 2.">
<div class="top"><span>Fundamentos</span><span class="pill">Integrante 1</span></div>
<div class="body">
<h2>¿Por qué <span class="acc">aproximar</span>?</h2>
<div class="g2">
  <div class="card">
    <div class="tag">SOLUCIÓN EXACTA</div>
    <h3>Fuerza Bruta</h3>
    <p>Siempre encuentra el óptimo <b>C*</b>, pero prueba demasiadas combinaciones:</p>
    <ul style="margin-top:8px">
      <li>Vertex Cover: hasta <b>2ⁿ</b> subconjuntos</li>
      <li>TSP: <b>(n − 1)!</b> recorridos</li>
      <li>Al crecer n, el tiempo se vuelve inviable.</li>
    </ul>
  </div>
  <div class="card" style="border-color:#FF7833;border-width:2.5px">
    <div class="tag" style="color:#FF7833">NUESTRA ALTERNATIVA</div>
    <h3>Algoritmo 2-Aproximado</h3>
    <p>No garantiza el óptimo exacto, pero corre en <b>tiempo polinomial</b> y asegura matemáticamente que el costo <b>C</b> nunca pasa del doble del óptimo:</p>
    <div class="formula" style="font-size:24px;padding:12px;margin-top:12px">Razón = C / C* ≤ 2</div>
  </div>
</div>
</div>
<div class="top bot"><span>Fundamentos · Factor de aproximación</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 2 (Slides 04 - 06) ==================== -->

<section class="slide blue" data-block="Integrante 2 · Vertex Cover" data-title="Problema Vertex Cover" data-time="2:00–2:35" data-note="Explicar el problema con la analogía de cámaras en cruces de pasillos o monitores en routers: queremos cubrir todas las aristas usando la menor cantidad posible de vértices.">
<div class="top"><span>Vertex Cover</span><span class="pill">Integrante 2</span></div>
<div class="body">
<h2>Problema <span class="acc">Vertex Cover</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">DEFINICIÓN</div>
    <h3>Cobertura mínima de vértices</h3>
    <p>Dado un grafo <b>G = (V, E)</b>, elegir el subconjunto más pequeño <b>C ⊆ V</b> tal que toda arista <b>(u, v)</b> tenga al menos uno de sus extremos dentro de C.</p>
    <div class="formula" style="font-size:19px;padding:10px;margin-top:14px">Para toda (u, v) ∈ E : u ∈ C o v ∈ C</div>
  </div>
  <div class="card">
    <div class="tag">EJEMPLO INTUITIVO</div>
    <h3>Vigilar todos los enlaces</h3>
    <ul>
      <li>Imagina un edificio donde los <b>vértices</b> son cruces y las <b>aristas</b> son pasillos.</li>
      <li>Queremos poner la menor cantidad de cámaras en cruces para vigilar <b>todos</b> los pasillos.</li>
      <li>Hallar el mínimo exacto es difícil, pero existe una <b>2-aproximación</b> muy rápida.</li>
    </ul>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Definición</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 2 · Vertex Cover" data-title="Algoritmo 2-aproximado de Vertex Cover" data-time="2:35–3:15" data-note="Leer los 3 pasos del algoritmo (tomar arista, agregar sus dos extremos, eliminar aristas que los tocan) y señalar cómo nuestro código en Python hace exactamente eso en una sola pasada O(V+E).">
<div class="top"><span>Vertex Cover</span><span class="pill">Integrante 2</span></div>
<div class="body">
<h2>Algoritmo <span class="acc">2-aproximado</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">IDEA DEL ALGORITMO</div>
<pre>1. Empezar con C = vacío.
2. Mientras queden aristas sin cubrir:
     a) Elegir una arista (u, v).
     b) Agregar u y v a C.
     c) Eliminar todas las aristas que
        tocan a u o a v.
3. Devolver C.</pre>
    <p class="small" style="margin-top:12px"><b>Complejidad:</b> recorre cada arista una sola vez → <b>O(V + E)</b>.</p>
  </div>
  <div class="codebox">
    <div class="tag" style="color:#5EEAD4">CÓDIGO PYTHON · vertex_cover.py</div>
<pre><span class="kw">def</span> <span class="fn">vertex_cover_2approx</span>(n, aristas):
    cubierto = [<span class="kw">False</span>] * n
    cobertura = set()
    elegidas = []

    <span class="kw">for</span> u, v <span class="kw">in</span> aristas:
        <span class="kw">if not</span> cubierto[u] <span class="kw">and not</span> cubierto[v]:
            cubierto[u] = cubierto[v] = <span class="kw">True</span>
            cobertura.add(u)
            cobertura.add(v)
            elegidas.append((u, v))

    <span class="kw">return</span> cobertura, elegidas</pre>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · 2-Aproximación</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 2 · Vertex Cover" data-title="Demo paso a paso: Vertex Cover" data-time="3:15–4:00" data-note="Presionar los botones uno por uno: Inicio -> (B,C) -> (E,F) -> 2-Aprox (4 nodos) -> Óptimo (3 nodos). Resaltar que 4/3 = 1.33 <= 2. Dar pase al Integrante 3.">
<div class="top"><span>Vertex Cover</span><span class="pill hot">Demo interactiva · Integrante 2</span></div>
<div class="body">
<div class="g2c">
<div>
  <h2>Ejemplo <span class="acc">paso a paso</span></h2>
  <p class="lead">Grafo con 6 nodos y 7 aristas:</p>
  <div class="card" style="margin-top:14px">
    <div class="tag">SEGUIMIENTO</div>
    <ul>
      <li><b>Paso 1:</b> procesamos primero <b>(B, C)</b> → agregamos B y C, y eliminamos las 6 aristas incidentes a B o C.</li>
      <li><b>Paso 2:</b> solo queda <b>(E, F)</b> → agregamos E y F.</li>
      <li><b>Resultado 2-aprox:</b> &#123;B, C, E, F&#125; (<b>4 nodos</b>).</li>
      <li><b>Óptimo real:</b> &#123;B, C, E&#125; (<b>3 nodos</b>) → razón <b>4/3 = 1.33 ≤ 2</b>.</li>
    </ul>
  </div>
</div>
<div class="stage">
<div class="lbl" id="vcs">Grafo original: 6 nodos, 7 aristas</div>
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
<button class="btn" data-vc="4">Óptimo (3)</button>
</div>
</div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Ejemplo interactivo</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 3 (Slides 07 - 08) ==================== -->

<section class="slide cream" data-block="Integrante 3 · Demostración VC" data-title="Demostración Vertex Cover: |C| ≤ 2|C*|" data-time="4:00–5:00" data-note="Explicar la demostración en 3 ideas simples: las aristas elegidas A no comparten nodos -> el óptimo C* necesita al menos 1 nodo por cada arista de A (|C*| >= |A|) -> nosotros metemos 2 por arista (|C| = 2|A| <= 2|C*|).">
<div class="top"><span>Vertex Cover · Demostración</span><span class="pill">Integrante 3</span></div>
<div class="body">
<h2>¿Por qué <span class="acc">|C| ≤ 2 · |C*|</span>?</h2>
<div class="formula">|C| = 2 · |A| ≤ 2 · |C*| &nbsp;⟹&nbsp; |C| / |C*| ≤ 2</div>
<div class="g3">
  <div class="card">
    <div class="tag">PASO 1 · ARISTAS SEPARADAS</div>
    <h3>Ninguna comparte nodos</h3>
    <p>Sea <b>A</b> el conjunto de aristas que eligió el algoritmo. Como en cada paso borramos las aristas que tocan a u y v, <b>dos aristas de A nunca comparten un vértice</b>.</p>
  </div>
  <div class="card">
    <div class="tag">PASO 2 · MÍNIMO DEL ÓPTIMO</div>
    <h3>|C*| ≥ |A|</h3>
    <p>La solución óptima <b>C*</b> debe cubrir cada arista de A. Como no se tocan entre sí, un mismo vértice no puede cubrir dos aristas de A; así que <b>C* necesita al menos 1 nodo por cada arista de A</b>.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">PASO 3 · CONCLUSIÓN</div>
    <h3>A lo sumo el doble</h3>
    <p>Nuestro algoritmo agrega exactamente <b>2 nodos</b> por cada arista de A, mientras el óptimo toma al menos <b>1</b>:</p>
    <p style="margin-top:8px;font-family:Consolas,monospace;color:#FF7833"><b>|C| = 2|A| ≤ 2|C*|</b></p>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Demostración formal</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 3 · Demostración VC" data-title="Fuerza bruta: Vertex Cover" data-time="5:00–5:50" data-note="Mostrar que para calcular la razón exacta necesitamos el óptimo real en instancias pequeñas, y para eso implementamos fuerza bruta probando subconjuntos por tamaño creciente. Dar pase al Integrante 4.">
<div class="top"><span>Vertex Cover · Fuerza Bruta</span><span class="pill">Integrante 3</span></div>
<div class="body">
<h2>Fuerza bruta: <span class="acc">Vertex Cover</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">CÓMO OBTENEMOS EL ÓPTIMO C*</div>
    <ul>
      <li>Probamos los subconjuntos de vértices por tamaño creciente: primero de 0, luego de 1, de 2, etc.</li>
      <li>El primer subconjunto que cubra todas las aristas es garantizadamente el <b>óptimo C*</b>.</li>
      <li><b>Costo peor caso:</b> <b>O(2ⁿ · E)</b>. Sirve para verificar la razón en grafos pequeños (n = 4 a 18), pero crece muy rápido.</li>
    </ul>
  </div>
  <div class="codebox">
    <div class="tag" style="color:#5EEAD4">CÓDIGO PYTHON · vertex_cover.py</div>
<pre><span class="kw">def</span> <span class="fn">vertex_cover_fuerza_bruta</span>(n, aristas):
    <span class="kw">for</span> tam <span class="kw">in</span> range(n + 1):
        <span class="kw">for</span> sub <span class="kw">in</span> itertools.combinations(range(n), tam):
            candidato = set(sub)
            <span class="kw">if</span> es_cobertura_valida(candidato, aristas):
                <span class="kw">return</span> candidato
    <span class="kw">return</span> set(range(n))</pre>
    <p class="small" style="margin-top:12px;color:#DCE6FA">Con n = 18 el óptimo tomó <b>{vc_last['tiempo_fb_ms']:.1f} ms</b> frente a <b>{vc_last['tiempo_apx_ms']:.4f} ms</b> de la 2-aproximación.</p>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Comparación exacta</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 4 (Slides 09 - 11) ==================== -->

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Problema TSP Métrico" data-time="5:50–6:30" data-note="Presentar el problema del viajante (visitar todas las ciudades y volver al inicio gastando lo mínimo) y explicar la desigualdad triangular con la frase intuitiva: ir directo nunca es más largo que dar un rodeo.">
<div class="top"><span>TSP Métrico</span><span class="pill">Integrante 4</span></div>
<div class="body">
<h2>Problema <span class="acc">TSP Métrico</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">DEFINICIÓN</div>
    <h3>Problema del Viajante (TSP)</h3>
    <p>Dadas <b>n ciudades</b> todas conectadas entre sí con distancias positivas, encontrar el recorrido cerrado (<b>ciclo hamiltoniano</b>) que visite cada ciudad una sola vez y regrese al inicio con el <b>menor costo total</b>.</p>
  </div>
  <div class="card" style="border-color:#FF7833;border-width:2.5px">
    <div class="tag" style="color:#FF7833">¿POR QUÉ «MÉTRICO»?</div>
    <h3>Desigualdad triangular</h3>
    <div class="formula" style="font-size:20px;padding:10px">c(u, w) ≤ c(u, v) + c(v, w)</div>
    <p>Significa que <b>ir directo de u a w nunca es más largo que pasar por otra ciudad v</b>. Se cumple siempre en mapas con distancias euclidianas, y es la clave para que los atajos funcionen.</p>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Definición</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Algoritmo 2-aproximado de TSP (MST + Preorden)" data-time="6:30–7:10" data-note="Mostrar las 3 etapas (raíz -> MST con Prim -> preorden cerrando el ciclo) y señalar que el código reutiliza Prim en O(V^2) y un DFS en preorden de 4 líneas.">
<div class="top"><span>TSP Métrico</span><span class="pill">Integrante 4</span></div>
<div class="body">
<h2>Algoritmo <span class="acc">MST + Preorden</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">TRES PASOS</div>
<pre>1. Elegir una ciudad inicial (raíz r).
2. Construir el Árbol de Expansión Mínima
   (MST) usando el algoritmo de Prim.
3. Recorrer el MST en preorden (DFS),
   visitando cada ciudad la primera vez
   que aparece, y volver a la raíz r.</pre>
    <p class="small" style="margin-top:12px"><b>Complejidad:</b> Prim sobre matriz de distancias cuesta <b>O(V²)</b> y el preorden <b>O(V)</b> → total <b>O(V²)</b>.</p>
  </div>
  <div class="codebox">
    <div class="tag" style="color:#5EEAD4">CÓDIGO PYTHON · tsp_metrico.py</div>
<pre><span class="kw">def</span> <span class="fn">recorrido_preorden</span>(hijos, nodo, orden):
    orden.append(nodo)
    <span class="kw">for</span> vecino <span class="kw">in</span> hijos[nodo]:
        recorrido_preorden(hijos, vecino, orden)

<span class="kw">def</span> <span class="fn">tsp_2approx</span>(dist, raiz=0):
    hijos, costo_mst = prim_mst(dist, raiz)
    tour = []
    recorrido_preorden(hijos, raiz, tour)
    costo_tour = costo_recorrido(tour, dist)
    <span class="kw">return</span> tour, costo_tour, costo_mst</pre>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · 2-Aproximación</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Demo paso a paso: TSP Métrico" data-time="7:10–7:50" data-note="Hacer clic en los 4 botones: 1) MST (13.3), 2) Ida y vuelta (26.6), 3) Preorden con atajos (21.5), 4) Óptimo (17.3). Señalar cómo el atajo 3->4 ahorra camino. Dar pase al Integrante 5.">
<div class="top"><span>TSP Métrico</span><span class="pill hot">Demo interactiva · Integrante 4</span></div>
<div class="body">
<div class="g2c">
<div>
  <h2>Ejemplo <span class="acc">paso a paso</span></h2>
  <p class="lead">5 ciudades en el plano con sus distancias reales:</p>
  <div class="card" style="margin-top:14px">
    <div class="tag">EVOLUCIÓN DEL RECORRIDO</div>
    <ul>
      <li><b>1. MST T:</b> conecta las 5 ciudades con costo <b>13.3</b>.</li>
      <li><b>2. Ida y vuelta W:</b> recorre cada arista dos veces → <b>26.6</b>.</li>
      <li><b>3. Preorden H:</b> 1→2→3→4→5→1 usa atajos directos → <b>21.5</b>.</li>
      <li><b>4. Óptimo H*:</b> 1→2→3→5→4→1 cuesta <b>17.3</b> (razón <b>1.24 ≤ 2</b>).</li>
    </ul>
  </div>
</div>
<div class="stage">
<div class="lbl" id="tss">Etapa 1: Árbol de expansión mínima T (costo = 13.3)</div>
<svg viewBox="0 0 430 275">
  <g id="ts-mst" stroke="#FFFFFF" stroke-width="3.5">
    <line x1="85" y1="138" x2="185" y2="50"/><line x1="85" y1="138" x2="185" y2="226"/>
    <line x1="185" y1="50" x2="315" y2="58"/><line x1="185" y1="226" x2="320" y2="218"/>
  </g>
  <g font-family="Consolas,monospace" font-size="11" fill="#DCE6FA" font-weight="bold">
    <text x="118" y="84">3.3</text><text x="118" y="200">3.3</text>
    <text x="248" y="42">3.3</text><text x="252" y="242">3.4</text>
  </g>
  <g id="ts-walk" opacity="0" fill="none" stroke="#5EEAD4" stroke-width="2.5" stroke-dasharray="5 4">
    <path d="M88 128 L182 42 L315 50 L315 66 L188 58 L98 138 L188 218 L320 210 L320 226 L182 234 L82 146"/>
  </g>
  <g id="ts-tour" opacity="0">
    <path d="M85 138 L185 50 L315 58 L185 226 L320 218 Z" fill="rgba(255,77,0,.14)" stroke="#FF7833" stroke-width="3.8" stroke-dasharray="8 5"/>
    <text x="262" y="138" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#FF7833">atajo 3→4 (5.3)</text>
    <text x="195" y="170" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#FF7833">atajo 5→1 (6.2)</text>
  </g>
  <g id="ts-opt" opacity="0">
    <path d="M85 138 L185 50 L315 58 L320 218 L185 226 Z" fill="rgba(94,234,212,.14)" stroke="#5EEAD4" stroke-width="4"/>
    <text x="334" y="142" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#5EEAD4">3→5 (4.0)</text>
  </g>
  <g font-family="Consolas,monospace" font-weight="bold" fill="#fff" text-anchor="middle" stroke="#fff" stroke-width="2.5">
    <circle cx="85" cy="138" r="20" fill="#FF4D00"/><circle cx="185" cy="50" r="18" fill="#072670"/><circle cx="315" cy="58" r="18" fill="#072670"/><circle cx="185" cy="226" r="18" fill="#072670"/><circle cx="320" cy="218" r="18" fill="#072670"/>
    <g stroke="none"><text x="85" y="143">1</text><text x="185" y="55">2</text><text x="315" y="63">3</text><text x="185" y="231">4</text><text x="320" y="223">5</text></g>
  </g>
</svg>
<div class="ctrls">
  <button class="btn on" data-ts="0">1. MST (13.3)</button>
  <button class="btn" data-ts="1">2. Ida/Vuelta (26.6)</button>
  <button class="btn" data-ts="2">3. Preorden (21.5)</button>
  <button class="btn" data-ts="3">4. Óptimo (17.3)</button>
</div>
</div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Ejemplo interactivo</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 5 (Slides 12 - 13) ==================== -->

<section class="slide cream" data-block="Integrante 5 · Demostración TSP" data-title="Demostración TSP: c(H) ≤ 2c(H*)" data-time="7:50–8:50" data-note="Explicar la cadena en 3 frases claras: 1) Quitar una arista al óptimo deja un árbol, así que MST <= óptimo. 2) Ir y volver por el MST cuesta 2*MST. 3) Saltar nodos repetidos con atajos nunca sube el costo por desigualdad triangular.">
<div class="top"><span>TSP Métrico · Demostración</span><span class="pill">Integrante 5</span></div>
<div class="body">
<h2>¿Por qué <span class="acc">c(H) ≤ 2 · c(H*)</span>?</h2>
<div class="formula">c(H) ≤ c(W) = 2 · c(T) ≤ 2 · c(H*) &nbsp;⟹&nbsp; c(H) / c(H*) ≤ 2</div>
<div class="g3">
  <div class="card">
    <div class="tag">PASO 1 · MST VS ÓPTIMO</div>
    <h3>c(T) ≤ c(H*)</h3>
    <p>Si al ciclo óptimo <b>H*</b> le quitamos una arista cualquiera, queda un árbol que conecta todas las ciudades. Como <b>T</b> es el árbol de costo <i>mínimo</i>, <b>c(T) ≤ c(H*)</b>.</p>
  </div>
  <div class="card">
    <div class="tag">PASO 2 · RECORRIDO DOBLE</div>
    <h3>c(W) = 2 · c(T)</h3>
    <p>El recorrido completo <b>W</b> del árbol T pasa por cada arista exactamente <b>dos veces</b> (una de ida y otra de vuelta). Por eso su costo es exactamente <b>2 · c(T)</b>.</p>
  </div>
  <div class="card darkcard">
    <div class="tag">PASO 3 · ATAJOS</div>
    <h3>c(H) ≤ c(W)</h3>
    <p>Al quedarnos solo con el preorden <b>H</b>, reemplazamos desvíos por <b>atajos directos</b>. Por la desigualdad triangular el costo nunca sube:</p>
    <p style="margin-top:8px;font-family:Consolas,monospace;color:#FF7833"><b>c(H) ≤ 2·c(T) ≤ 2·c(H*)</b></p>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Demostración formal</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 5 · Demostración TSP" data-title="Fuerza bruta: TSP Métrico" data-time="8:50–9:40" data-note="Mostrar cómo obtenemos el óptimo exacto del TSP fijando la ciudad 0 y probando las (n-1)! permutaciones. Recalcar por qué en n=10 ya son 362,880 recorridos (~649 ms). Dar pase al Integrante 6.">
<div class="top"><span>TSP Métrico · Fuerza Bruta</span><span class="pill">Integrante 5</span></div>
<div class="body">
<h2>Fuerza bruta: <span class="acc">TSP Métrico</span></h2>
<div class="g2">
  <div class="card">
    <div class="tag">CÓMO OBTENEMOS EL ÓPTIMO H*</div>
    <ul>
      <li>Fijamos la ciudad <code>0</code> como punto de partida.</li>
      <li>Generamos todas las <b>(n − 1)!</b> permutaciones de las ciudades restantes y sumamos el costo del ciclo.</li>
      <li><b>Tiempo:</b> hay <b>(n − 1)!</b> recorridos y calcular cada costo toma <b>O(n)</b>; total <b>O(n · (n − 1)!) = O(n!)</b>. Con n = 10 son <b>362,880</b> recorridos; con n = 13, más de <b>479 millones</b>.</li>
    </ul>
  </div>
  <div class="codebox">
    <div class="tag" style="color:#5EEAD4">CÓDIGO PYTHON · tsp_metrico.py</div>
<pre><span class="kw">def</span> <span class="fn">tsp_fuerza_bruta</span>(dist):
    n = len(dist)
    mejor_costo = math.inf
    mejor_tour = []
    <span class="kw">for</span> perm <span class="kw">in</span> itertools.permutations(range(1, n)):
        tour = [0, *perm]
        costo = costo_recorrido(tour, dist)
        <span class="kw">if</span> costo &lt; mejor_costo:
            mejor_costo, mejor_tour = costo, tour
    <span class="kw">return</span> mejor_tour, mejor_costo</pre>
    <p class="small" style="margin-top:10px;color:#DCE6FA">En n = 10 tomó <b>{tsp_last['tiempo_fb_ms']:.1f} ms</b> frente a <b>{tsp_last['tiempo_apx_ms']:.4f} ms</b> de la 2-aproximación.</p>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Comparación exacta</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 6 (Slides 14 - 16) ==================== -->

<section class="slide cream" data-block="Integrante 6 · Resultados y Cierre" data-title="Gráfica 1: Razón obtenida vs n" data-time="9:40–10:30" data-note="Mostrar que probamos 286 instancias reales en Python y en NINGUNA se pasó de la línea roja 2.0. En promedio los resultados son mucho mejores que el peor caso (1.39–1.77 en VC y 1.04–1.19 en TSP).">
<div class="top"><span>Resultados Experimentales · Gráfica 1</span><span class="pill hot">Integrante 6</span></div>
<div class="body">
<h2>Razón obtenida <span class="acc">vs. n</span></h2>
<div class="chartstage">
  {svg_razon}
</div>
<div class="kpi-strip">
  <div class="kbox"><div class="knum">{vc_max:.2f} ≤ 2</div><div class="ktxt">Máximo en Vertex Cover ({vc_total} grafos)</div></div>
  <div class="kbox"><div class="knum">{tsp_max:.2f} ≤ 2</div><div class="ktxt">Máximo en TSP Métrico ({tsp_total} mapas)</div></div>
  <div class="kbox"><div class="knum">0 / {total_inst}</div><div class="ktxt">Instancias que superaron 2.0</div></div>
</div>
</div>
<div class="top bot"><span>Resultados · Razón = Aproximación / Óptimo</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 6 · Resultados y Cierre" data-title="Gráfica 2: Tiempo de ejecución vs n" data-time="10:30–11:15" data-note="Señalar lo visual de la gráfica: la fuerza bruta (naranja) se dispara de golpe mientras la 2-aproximación (azul) se queda pegada a 0 ms (decenas de miles de veces más rápida).">
<div class="top"><span>Resultados Experimentales · Gráfica 2</span><span class="pill hot">Integrante 6</span></div>
<div class="body">
<h2>Tiempo de ejecución <span class="acc">vs. n</span></h2>
<div class="chartstage">
  {svg_tiempo}
</div>
<div class="kpi-strip">
  <div class="kbox"><div class="knum">{vc_speedup:,.0f}×</div><div class="ktxt">Más rápido en VC (n = {vc_last['n']})</div></div>
  <div class="kbox"><div class="knum">{tsp_speedup:,.0f}×</div><div class="ktxt">Más rápido en TSP (n = {tsp_last['n']})</div></div>
  <div class="kbox"><div class="knum">&lt; 0.04 ms</div><div class="ktxt">Tiempo de ambas 2-aproximaciones</div></div>
</div>
</div>
<div class="top bot"><span>Resultados · Fuerza Bruta vs 2-Aproximación</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue conclusions" data-block="Integrante 6 · Resultados y Cierre" data-title="Conclusiones" data-time="11:15–12:00" data-note="Resumir las 3 conclusiones y agradecer. Si sobran 20 segundos o el profesor pide ver el programa corriendo, ejecutar python3 demo.py.">
<div class="top"><span>Cierre</span><span class="badge">Conclusiones · Integrante 6</span></div>
<div class="body">
<h2>Resumen y <span class="acc">conclusiones</span></h2>
<div class="card" style="padding:14px">
  <table>
    <thead><tr><th>Aspecto</th><th>Vertex Cover</th><th>TSP Métrico</th></tr></thead>
    <tbody>
      <tr><td><b>Fuerza bruta</b></td><td>O(2ⁿ · E) · n={vc_last['n']} → {vc_last['tiempo_fb_ms']:.1f} ms</td><td>O(n!) · n={tsp_last['n']} → {tsp_last['tiempo_fb_ms']:.1f} ms</td></tr>
      <tr><td><b>2-Aproximación</b></td><td>O(V + E) · n={vc_last['n']} → {vc_last['tiempo_apx_ms']:.4f} ms</td><td>O(V²) · n={tsp_last['n']} → {tsp_last['tiempo_apx_ms']:.4f} ms</td></tr>
      <tr><td><b>Base de la prueba</b></td><td>Aristas disjuntas A: |C| = 2|A| ≤ 2|C*|</td><td>MST T + atajos: c(H) ≤ 2·c(T) ≤ 2·c(H*)</td></tr>
      <tr><td><b>Razón experimental</b></td><td>Media 1.39 – 1.77 · Máx <b>{vc_max:.2f}</b></td><td>Media 1.04 – 1.19 · Máx <b>{tsp_max:.2f}</b></td></tr>
    </tbody>
  </table>
</div>
<div class="g3">
  <div class="card"><div class="tag">1. GARANTÍA</div><p>Demostramos y comprobamos en <b>{total_inst} instancias reales</b> que ninguno de los dos algoritmos supera el factor 2.</p></div>
  <div class="card"><div class="tag">2. VELOCIDAD</div><p>Pasamos de tiempos exponenciales/factoriales a fracciones de milisegundo.</p></div>
  <div class="card" style="border-color:#FF7833"><div class="tag" style="color:#FF7833">3. PRÁCTICA</div><p>En la práctica la razón promedio queda muy debajo de 2. Código verificable con <code>python3 demo.py</code>.</p></div>
</div>
</div>
<div class="top bot"><span>¡Gracias! · Preguntas (3 min)</span><span class="counter navhint"></span></div>
</section>

</div>
<div class="bar" id="bar"></div>

<div class="notes-drawer" id="notesDrawer">
  <div class="notes-head"><span id="notesMeta"></span><span>Presiona N para ocultar</span></div>
  <div id="notesBody"></div>
</div>

<div class="overview" id="overview">
  <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,.3);padding-bottom:10px">
    <strong style="font-family:'Arial Black',Impact,sans-serif;font-size:24px;text-transform:uppercase">Índice de diapositivas (16 slides · 6 integrantes)</strong>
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
  notesMeta.textContent = `Slide ${{pad(cur + 1)}}/${{pad(total)}} · ${{s.dataset.block || ''}} · ${{s.dataset.time || ''}}`;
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

// Demo interactiva 1: Vertex Cover
const E = ['e-bc','e-ab','e-ac','e-bd','e-be','e-cd','e-ef'];
const N = ['a','b','c','d','e','f'];
const dim = 'rgba(255,255,255,.12)', norm = 'rgba(255,255,255,.42)';
function setE(ids, c, w) {{
  ids.forEach(i => {{ const l = document.getElementById(i); l.setAttribute('stroke', c); l.setAttribute('stroke-width', w || 3); }});
}}
function setN(ids, c) {{
  ids.forEach(i => document.querySelector('#n-' + i + ' circle').setAttribute('fill', c));
}}
const vcText = [
  'Grafo original: 6 nodos, 7 aristas',
  'Paso 1: procesamos primero (B, C) → C = {{B, C}} y eliminamos las 6 aristas incidentes a B o C',
  'Paso 2: solo queda (E, F) → C = {{B, C, E, F}} y ya no quedan aristas',
  '2-Aproximación: |C| = 4 nodos (razón 4/3 = 1.33 ≤ 2)',
  'Óptimo exacto: C* = {{B, C, E}} (3 nodos cubren las 7 aristas)'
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

// Demo interactiva 2: TSP Métrico
const tsLabels = [
  'Etapa 1: Árbol de expansión mínima T (costo = 13.3)',
  'Etapa 2: Recorrido ida y vuelta W sobre el árbol (2 × 13.3 = 26.6)',
  'Etapa 3: Preorden H con atajos directos 3→4 y 5→1 (costo = 21.5 ≤ 26.6)',
  'Etapa 4: Recorrido óptimo H* = 1→2→3→5→4→1 (costo = 17.3 · razón = 1.24 ≤ 2)'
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


def main() -> None:
    if not RES_FILE.exists():
        raise FileNotFoundError(f"Falta {RES_FILE}. Ejecuta experimentos.py primero.")
    datos = json.loads(RES_FILE.read_text(encoding="utf-8"))
    html = construir_html(datos)
    OUT_INDEX.write_text(html, encoding="utf-8")
    OUT_HTML.write_text(html, encoding="utf-8")
    n_slides = html.count('<section class="slide')
    print(f"Presentación compacta generada: {n_slides} diapositivas ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
