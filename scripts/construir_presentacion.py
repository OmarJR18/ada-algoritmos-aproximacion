"""
Construye la presentación HTML autocontenida compacta (16 diapositivas, 6 integrantes)
en index.html y aproximacion_P_NP.html a partir de:
  - resultados/resultados.json
  - graficas/razon_vs_n.svg y graficas/tiempo_vs_n.svg

Características:
  - Layout expandido a pantalla completa, optimizado para proyección en pizarra.
  - Ecuaciones con tipografía matemática estilo LaTeX (KaTeX + respaldo MathML nativo).
  - Seguimiento interactivo paso a paso integrado en los 4 bloques de código Python.

Uso:
    python3 scripts/construir_presentacion.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(__file__).resolve().parent.parent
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<style>
:root{{
  --cobalt:#0A369D;--dark:#06205E;--cream:#F6F4EC;--ink:#0F172A;--muted:#475569;
  --accent:#FF4D00;--accent-soft:#FF7833;--teal:#0D9488;
  --gl:rgba(255,255,255,.09);--gd:rgba(15,23,42,.07);
  --font-title:'Anton',Impact,sans-serif;
  --font-display:'Space Grotesk','Plus Jakarta Sans',system-ui,-apple-system,sans-serif;
  --font-sans:'Plus Jakarta Sans',system-ui,-apple-system,sans-serif;
  --font-mono:'JetBrains Mono',ui-monospace,'Cascadia Code',Consolas,monospace;
  --font-math:'KaTeX_Main','STIX Two Math','Cambria Math','Latin Modern Math','Times New Roman',serif;
  --radius:12px;
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:var(--font-sans);background:#050B1C;overflow:hidden;user-select:none;-webkit-font-smoothing:antialiased}}
.deck{{width:100vw;height:100vh;position:relative}}
.slide{{
  position:absolute;inset:0;
  padding:clamp(18px,2.4vh,28px) clamp(28px,3.6vw,54px) clamp(16px,2vh,22px);
  display:flex;flex-direction:column;
  opacity:0;visibility:hidden;pointer-events:none;overflow:hidden;transform:translateX(20px);
  transition:opacity .38s cubic-bezier(.16,1,.3,1),transform .38s cubic-bezier(.16,1,.3,1),visibility 0s linear .38s
}}
.slide.active{{opacity:1;visibility:visible;pointer-events:auto;transform:none;transition-delay:0s}}
.slide.active .body>*{{animation:up .44s cubic-bezier(.16,1,.3,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
@media(prefers-reduced-motion:reduce){{.slide,.slide.active .body>*{{animation:none!important;transition-duration:.01ms!important}}}}

.blue{{
  background-color:var(--cobalt);
  background-image:
    radial-gradient(circle at 88% 12%,rgba(255,120,51,.14),transparent 42%),
    linear-gradient(to right,var(--gl) 1px,transparent 1px),
    linear-gradient(to bottom,var(--gl) 1px,transparent 1px);
  background-size:100% 100%,64px 64px,64px 64px;
  color:#fff
}}
.cream{{
  background-color:var(--cream);
  background-image:
    linear-gradient(to right,var(--gd) 1px,transparent 1px),
    linear-gradient(to bottom,var(--gd) 1px,transparent 1px);
  background-size:64px 64px;
  color:var(--ink)
}}

.top{{
  display:flex;justify-content:space-between;align-items:center;
  font-family:var(--font-mono);font-size:clamp(12px,1.02vw,14.5px);font-weight:500;
  letter-spacing:.07em;text-transform:uppercase;
  border-bottom:1.5px solid rgba(255,255,255,.26);padding-bottom:10px;opacity:.9;flex-shrink:0
}}
.cream .top{{border-bottom-color:rgba(15,23,42,.18)}}
.bot{{border-bottom:0;border-top:1.5px solid rgba(255,255,255,.26);padding:10px 0 0;margin-top:12px}}
.cream .bot{{border-top-color:rgba(15,23,42,.18)}}

.body{{
  flex:1;display:flex;flex-direction:column;justify-content:flex-start;
  min-height:0;gap:clamp(14px,1.9vh,22px);padding:clamp(10px,1.6vh,18px) 0 2px
}}

h1,h2{{font-family:var(--font-title);font-weight:400;text-transform:uppercase;letter-spacing:.015em;line-height:1.02}}
h2{{font-size:clamp(34px,4.2vw,60px);flex-shrink:0}}
.acc{{color:var(--accent)}}.blue .acc{{color:var(--accent-soft)}}
.lead{{font-size:clamp(18px,1.8vw,25px);line-height:1.45;opacity:.95;max-width:none}}
.small{{font-size:clamp(14.5px,1.3vw,18.5px);line-height:1.46;opacity:.92}}

/* Grillas expandidas a toda la diapositiva */
.g2{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(18px,2.2vw,30px);flex:1;min-height:0;align-items:stretch}}
.g2c{{display:grid;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);gap:clamp(18px,2.2vw,30px);flex:1;min-height:0;align-items:stretch}}
.g2w{{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,.92fr);gap:clamp(18px,2.2vw,30px);flex:1;min-height:0;align-items:stretch}}
.g3{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,1.9vw,26px);flex:1;min-height:0;align-items:stretch}}
.col-stack{{display:flex;flex-direction:column;gap:clamp(12px,1.6vh,18px);min-height:0}}
.col-stack .card{{flex:1}}
.map-stack .card{{padding:clamp(14px,1.6vh,20px) clamp(18px,2vw,24px);justify-content:center;gap:6px}}
.map-stack .card p{{font-size:clamp(15px,1.35vw,19.5px);line-height:1.42}}
.glossary{{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 14px;
  margin-top:4px
}}
.g-item{{
  background:rgba(255,255,255,.07);border-left:3px solid #93C5FD;
  padding:7px 10px;border-radius:0 7px 7px 0;
  font-size:clamp(13.5px,1.18vw,17px);line-height:1.35
}}
.g-item.wide{{grid-column:1 / -1;border-left-color:var(--accent-soft);background:rgba(255,120,51,.11)}}

.card{{
  border-radius:var(--radius);
  padding:clamp(20px,2.3vw,30px) clamp(22px,2.5vw,34px);
  display:flex;flex-direction:column;justify-content:space-between;gap:clamp(10px,1.4vh,16px);
  min-height:0;transition:transform .28s ease,box-shadow .28s ease
}}
.card-main{{display:flex;flex-direction:column;gap:clamp(10px,1.4vh,16px);flex:1;justify-content:flex-start;padding-top:4px}}
.callout{{
  margin-top:auto;padding:clamp(10px,1.4vh,15px) clamp(14px,1.6vw,18px);
  border-radius:9px;border-left:3.5px solid var(--accent);
  font-size:clamp(15px,1.38vw,19.5px);line-height:1.45
}}
.blue .callout{{background:rgba(255,255,255,.08);border-left-color:var(--accent-soft);color:#E2E8F0}}
.cream .callout{{background:rgba(10,54,157,.06);border-left-color:var(--cobalt);color:var(--ink)}}
.darkcard .callout{{background:rgba(255,255,255,.08);border-left-color:var(--accent-soft);color:#E2E8F0}}
.card-foot{{
  padding-top:clamp(10px,1.3vh,14px);border-top:1px solid rgba(15,23,42,.12);
  font-size:clamp(15.5px,1.42vw,20.5px);flex-shrink:0
}}
.blue .card-foot,.darkcard .card-foot{{border-top-color:rgba(255,255,255,.16)}}

.blue .card{{
  background:rgba(6,32,94,.72);backdrop-filter:blur(8px);
  border:1.5px solid rgba(255,255,255,.24);
  box-shadow:0 12px 30px rgba(3,15,48,.22)
}}
.cream .card{{
  background:rgba(255,255,255,.94);
  border:1.5px solid rgba(15,23,42,.15);
  box-shadow:0 10px 28px rgba(15,23,42,.06)
}}
.card.featured{{border-color:var(--accent-soft);border-width:2.5px;box-shadow:0 14px 36px rgba(255,77,0,.18)}}
.card.darkcard{{background:#0F172A!important;color:#F8FAFC!important;border:1.5px solid #0F172A;box-shadow:0 14px 34px rgba(15,23,42,.18)}}
.card.darkcard .tag{{color:var(--accent-soft)}}
.slide.active .card:hover{{transform:translateY(-2px)}}

.card-head{{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-shrink:0}}
.step-num{{
  font-family:var(--font-display);font-weight:700;font-size:clamp(18px,1.7vw,24px);
  opacity:.24;line-height:1
}}
.darkcard .step-num{{color:#fff;opacity:.35}}

.card h3{{font-family:var(--font-display);font-size:clamp(22px,2.2vw,32px);font-weight:700;letter-spacing:-.02em;line-height:1.18}}
.card p,.card li{{font-size:clamp(17px,1.62vw,23.5px);line-height:1.5}}
.card ul{{padding-left:22px;display:flex;flex-direction:column;gap:clamp(8px,1.1vh,14px)}}
.step-list{{list-style:none;padding-left:0!important;gap:clamp(8px,1.1vh,12px)!important}}
.step-list li{{
  padding:8px 12px;border-radius:8px;border-left:3px solid transparent;
  transition:background .2s,border-color .2s,opacity .2s
}}
.step-list li.active-step{{background:rgba(255,120,51,.18);border-left-color:var(--accent-soft)}}
.step-list li.opt-step{{background:rgba(94,234,212,.15);border-left-color:#5EEAD4}}

.tag{{
  font-family:var(--font-mono);font-size:clamp(12px,1vw,14px);font-weight:700;
  letter-spacing:.1em;text-transform:uppercase;color:var(--accent)
}}
.blue .tag{{color:#93C5FD}}
.pill{{
  display:inline-block;border:1.5px solid currentColor;border-radius:6px;
  padding:3px 11px;font-family:var(--font-mono);font-size:clamp(11px,.95vw,13.5px);
  font-weight:700;letter-spacing:.06em;text-transform:uppercase
}}
.pill.hot{{background:var(--accent);border-color:var(--accent);color:#fff}}
.badge{{border:1.5px solid currentColor;border-radius:6px;padding:3px 11px;font-weight:700}}

/* Ecuaciones estilo LaTeX (KaTeX + respaldo MathML) */
.formula{{
  font-family:var(--font-math);font-size:clamp(24px,2.85vw,42px);
  padding:clamp(14px,2vh,22px) 28px;border-radius:var(--radius);
  text-align:center;flex-shrink:0;width:100%;
  display:flex;align-items:center;justify-content:center;line-height:1.25
}}
.blue .formula{{background:rgba(5,24,74,.76);border:2px solid rgba(255,255,255,.36)}}
.cream .formula{{background:#fff;border:2px solid var(--ink);box-shadow:0 8px 22px rgba(15,23,42,.07)}}
.card .formula{{font-size:clamp(21px,2.3vw,34px);padding:clamp(12px,1.6vh,18px) 18px}}
.tex-inline{{font-family:var(--font-math);font-size:1.08em;vertical-align:baseline}}
.tex-display .katex{{font-size:1em}}
.tex-accent{{color:var(--accent-soft)}}
.cream .tex-accent{{color:var(--accent)}}
.katex-display{{margin:0!important}}
math{{font-family:var(--font-math)}}

pre{{font-family:var(--font-mono);font-size:clamp(14.5px,1.34vw,19.5px);line-height:1.55;white-space:pre-wrap}}
code{{font-family:var(--font-mono);font-size:.92em}}

/* Caja de código con seguimiento paso a paso */
.codebox{{
  background:#0B1226;color:#E2E8F0;border-radius:var(--radius);
  border:1.5px solid rgba(255,255,255,.26);
  padding:clamp(16px,2vw,24px) clamp(18px,2.2vw,26px);
  display:flex;flex-direction:column;justify-content:space-between;gap:clamp(10px,1.3vh,14px);
  min-height:0;box-shadow:0 14px 34px rgba(2,6,23,.28)
}}
.cream .codebox{{border-color:#0F172A}}
.codebox .tag{{color:#5EEAD4}}
.code-head{{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-shrink:0}}
.code-lines{{
  font-family:var(--font-mono);font-size:clamp(13.5px,1.25vw,18.5px);line-height:1.5;
  display:flex;flex-direction:column;justify-content:center;flex:1;min-height:0;overflow:hidden
}}
.cl{{
  display:grid;grid-template-columns:28px 1fr;gap:10px;align-items:baseline;
  padding:2px 10px 2px 6px;border-left:3px solid transparent;border-radius:0 6px 6px 0;
  white-space:pre;transition:background .2s,border-color .2s,opacity .2s
}}
.cl .ln{{color:#64748B;text-align:right;font-size:.82em;user-select:none}}
.cl.hl{{background:rgba(255,120,51,.19);border-left-color:#FF7833;color:#FFFFFF}}
.cl.hl .ln{{color:#FF8B53;font-weight:700}}
.cl.dim{{opacity:.45}}
.codebox .kw{{color:#FF8B53;font-weight:700}}.codebox .cm{{color:#93C5FD}}.codebox .fn{{color:#5EEAD4;font-weight:700}}

.trace-bar{{
  background:rgba(15,23,42,.92);border:1px solid rgba(94,234,212,.32);border-radius:9px;
  padding:clamp(10px,1.3vh,14px) 14px;display:flex;flex-direction:column;gap:8px;flex-shrink:0
}}
.trace-top{{display:flex;justify-content:space-between;align-items:center;gap:10px}}
.trace-badge{{
  font-family:var(--font-mono);font-size:clamp(11px,.95vw,13px);font-weight:700;
  color:#5EEAD4;text-transform:uppercase;letter-spacing:.06em
}}
.trace-nav{{display:flex;gap:6px;align-items:center}}
.tbtn{{
  background:rgba(255,255,255,.08);color:#F8FAFC;border:1px solid rgba(255,255,255,.32);
  border-radius:6px;padding:4px 10px;font-family:var(--font-mono);
  font-size:clamp(11px,.95vw,13px);font-weight:700;cursor:pointer;transition:background .15s,border-color .15s
}}
.tbtn:hover{{background:var(--accent);border-color:var(--accent)}}
.trace-msg{{
  font-family:var(--font-sans);font-size:clamp(13.5px,1.18vw,17px);
  line-height:1.38;color:#F1F5F9
}}
.trace-vars{{
  font-family:var(--font-mono);font-size:clamp(12px,1.05vw,15px);
  color:#FDE68A;background:rgba(255,255,255,.05);padding:5px 9px;border-radius:6px;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap
}}

.stage{{
  border-radius:var(--radius);padding:clamp(14px,1.8vh,22px) clamp(16px,2vw,24px);
  display:flex;flex-direction:column;align-items:center;justify-content:space-between;
  min-height:0;height:100%;gap:10px
}}
.blue .stage{{background:rgba(5,24,74,.78);border:1.5px solid rgba(255,255,255,.26)}}
.cream .stage{{background:#fff;border:1.5px solid rgba(15,23,42,.18)}}
.stage svg{{flex:1;min-height:0;width:100%;height:100%;display:block}}

.chartstage{{
  flex:1;min-height:0;width:100%;
  border-radius:var(--radius);border:1.5px solid rgba(15,23,42,.18);background:#fff;
  padding:clamp(10px,1.4vh,16px) clamp(12px,1.6vw,20px);
  display:flex;align-items:center;justify-content:center;
  box-shadow:0 10px 28px rgba(15,23,42,.06)
}}
.chartstage svg{{width:100%;height:100%;max-height:100%;display:block}}

.lbl{{
  font-family:var(--font-mono);font-size:clamp(13px,1.15vw,16.5px);
  letter-spacing:.03em;opacity:.95;text-align:center;font-weight:700;flex-shrink:0
}}
.ctrls{{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;flex-shrink:0}}
.btn{{
  background:rgba(255,255,255,.06);color:inherit;
  border:1.5px solid rgba(255,255,255,.45);border-radius:8px;
  padding:8px 15px;font-family:var(--font-mono);font-size:clamp(12px,1.05vw,15px);
  font-weight:700;text-transform:uppercase;cursor:pointer;transition:background .18s,border-color .18s,transform .15s
}}
.btn:hover,.btn.on{{background:var(--accent);border-color:var(--accent);color:#fff}}
.btn:active{{transform:scale(.97)}}

table{{width:100%;border-collapse:collapse;font-family:var(--font-mono);font-size:clamp(14.5px,1.35vw,20px)}}
th,td{{border:1px solid rgba(255,255,255,.26);padding:clamp(9px,1.3vh,15px) 14px;text-align:center}}
.blue th{{background:rgba(255,255,255,.12);font-weight:700;font-family:var(--font-display);font-size:clamp(15.5px,1.45vw,21px)}}
.cream th,.cream td{{border-color:rgba(15,23,42,.18)}}
.cream th{{background:rgba(10,54,157,.09);font-weight:700}}

.conclusions .table-wrap{{padding:clamp(14px,1.8vh,22px) clamp(18px,2vw,26px);flex:1.05;justify-content:center}}
.conclusions .g3{{flex:.95}}
.conclusions .g3 .card{{padding:clamp(18px,2vw,26px) clamp(20px,2.2vw,28px);justify-content:flex-start;gap:clamp(8px,1.1vh,14px)}}
.conclusions .g3 .card .card-main{{justify-content:center;gap:6px}}
.conclusions .g3 .card h3{{font-size:clamp(19px,1.8vw,25px)}}
.conclusions .g3 .card p{{font-size:clamp(15.5px,1.42vw,20.5px);line-height:1.45}}

.kpi-strip{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,1.6vw,22px);flex-shrink:0}}
.kbox{{
  border-radius:var(--radius);border:1.5px solid rgba(15,23,42,.16);
  padding:clamp(11px,1.5vh,18px) clamp(16px,1.8vw,24px);
  background:rgba(255,255,255,.94);
  display:flex;align-items:baseline;justify-content:space-between;gap:12px;
  box-shadow:0 6px 18px rgba(15,23,42,.05)
}}
.kbox .knum{{font-family:var(--font-title);font-weight:400;letter-spacing:.02em;font-size:clamp(26px,2.8vw,40px);line-height:1;color:var(--accent);white-space:nowrap}}
.kbox .ktxt{{font-family:var(--font-sans);font-size:clamp(13px,1.15vw,17px);font-weight:600;color:var(--muted);text-align:right;line-height:1.25}}

/* Portada y Separadores */
.hero{{position:relative;flex:1;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.giant{{
  font-family:var(--font-title);font-weight:400;
  font-size:clamp(64px,10.5vw,160px);line-height:.9;letter-spacing:.015em;
  text-transform:uppercase;white-space:nowrap;z-index:2;text-align:center;
  margin-bottom:7vh;text-shadow:0 12px 36px rgba(4,18,58,.42)
}}
.cream .giant{{text-shadow:0 10px 28px rgba(15,23,42,.1)}}
.giant.sec-title{{font-size:clamp(70px,12.2vw,184px)}}
.giant-left,.giant-right{{display:block;white-space:nowrap}}
.giant-left{{transform:translateX(-4.5vw)}}
.giant-right{{transform:translateX(4.5vw)}}
.sculpt{{
  position:absolute;width:48vh;height:48vh;max-width:450px;max-height:450px;
  margin-bottom:7vh;z-index:1;opacity:.85;pointer-events:none;
  filter:drop-shadow(0 28px 40px rgba(0,0,0,.38))
}}
.cream .sculpt{{filter:drop-shadow(0 20px 28px rgba(15,23,42,.18))}}
.slide.active .sculpt{{animation:float 6s .35s ease-in-out infinite}}
@keyframes float{{0%,100%{{transform:translateY(0) rotateZ(-1.5deg)}}50%{{transform:translateY(-9px) rotateZ(1.5deg)}}}}
.caption{{
  position:absolute;bottom:14px;left:0;max-width:min(640px,58vw);
  font-size:clamp(16px,1.48vw,21.5px);line-height:1.48;z-index:10;
  background:rgba(6,32,94,.86);backdrop-filter:blur(8px);
  padding:18px 24px;border-left:4px solid var(--accent);border-radius:0 var(--radius) var(--radius) 0
}}
.cream .caption{{
  background:rgba(255,255,255,.94);color:var(--ink);
  border:1.5px solid rgba(15,23,42,.16);border-left:4px solid var(--accent);
  box-shadow:0 10px 26px rgba(15,23,42,.08)
}}
.kpi{{position:absolute;bottom:14px;right:0;text-align:right;z-index:10;display:flex;gap:30px}}
.kpi .num{{font-family:var(--font-title);font-weight:400;letter-spacing:.02em;font-size:clamp(42px,5vw,66px);line-height:1}}
.cream .kpi .num{{color:var(--cobalt)}}
.kl{{font-family:var(--font-mono);font-size:clamp(12px,1.05vw,15px);letter-spacing:.08em;text-transform:uppercase;opacity:.88;margin-top:6px}}

.bar{{position:fixed;left:0;bottom:0;height:4px;background:var(--accent);transition:width .3s;z-index:60}}
.navhint{{cursor:pointer;text-decoration:underline dotted;text-underline-offset:4px}}
.notes-drawer{{
  position:fixed;left:50%;bottom:16px;transform:translateX(-50%);width:min(940px,92vw);
  background:rgba(15,23,42,.96);color:#F8FAFC;border:2px solid var(--accent);border-radius:var(--radius);
  padding:16px 22px;z-index:80;display:none;font-size:15px;line-height:1.5;box-shadow:0 20px 44px rgba(0,0,0,.45)
}}
.notes-drawer.open{{display:block}}
.notes-head{{display:flex;justify-content:space-between;font-family:var(--font-mono);font-size:12px;text-transform:uppercase;color:var(--accent-soft);margin-bottom:6px}}
.overview{{position:fixed;inset:0;background:rgba(5,12,32,.95);z-index:90;display:none;padding:28px 44px;overflow-y:auto;color:#fff}}
.overview.open{{display:block}}
.ov-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:18px}}
.ov-item{{border:1.5px solid rgba(255,255,255,.24);border-radius:10px;padding:14px 16px;cursor:pointer;background:rgba(10,54,157,.32);transition:border-color .18s,background .18s}}
.ov-item:hover,.ov-item.cur{{border-color:var(--accent);background:rgba(255,77,0,.22)}}
.ov-item .ov-n{{font-family:var(--font-mono);font-size:12px;color:var(--accent-soft);font-weight:700}}
.ov-item .ov-t{{font-family:var(--font-display);font-size:16px;font-weight:700;margin-top:4px}}
.ov-item .ov-b{{font-size:12px;opacity:.8;margin-top:4px;font-family:var(--font-mono)}}
</style>
</head>
<body>
<div class="deck" id="deck">

<!-- ==================== INTEGRANTE 1 (Slides 01 - 03) ==================== -->

<section class="slide blue active" data-block="Integrante 1 · Fundamentos" data-title="Portada" data-time="0:00–0:30" data-note="Saludar, presentar el tema y explicar en una frase qué haremos: ver dos problemas difíciles (Vertex Cover y TSP métrico) y algoritmos rápidos que garantizan no pasar del doble del óptimo.">
<div class="top"><span>Análisis y Diseño de Algoritmos · Clases P y NP</span><span class="badge">2-Aproximación</span></div>
<div class="hero">
<div class="giant"><span class="giant-left">Algoritmos de</span><span class="giant-right">Aproximación</span></div>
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
<div class="caption"><strong>Vertex Cover &amp; TSP Métrico</strong><br>Algoritmos polinomiales para problemas NP-completos con garantía de no superar el doble del óptimo (<span class="acc tex-inline" data-tex="\\rho \\le 2"><math><mi>ρ</mi><mo>≤</mo><mn>2</mn></math></span>).</div>
<div class="kpi"><div class="num">≤ 2.0×</div><div class="kl">Factor de aproximación</div></div>
</div>
<div class="top bot"><span>Teclas: ←/→ avanzar · G índice · N notas · F pantalla completa</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 1 · Fundamentos" data-title="Mapa de Complejidad: P vs. NP" data-time="0:30–1:15" data-note="Explicar con el diagrama y las 3 tarjetas: P se resuelve rápido (ordenar, camino mínimo, MST), NP se verifica rápido (como un Sudoku; sigue abierto si P=NP), y NP-completo son los más difíciles de NP en decisión (si uno tuviera solución rápida, P=NP).">
<div class="top"><span>Fundamentos · Asumiendo P ≠ NP</span><span class="pill">Integrante 1</span></div>
<div class="body">
<h2>Mapa de complejidad: <span class="acc">P vs. NP</span></h2>
<div class="g2w">
  <div class="stage">
    <div class="lbl">Relación exacta de clases · NP-completo = NP ∩ NP-difícil</div>
    <svg viewBox="0 0 560 325" preserveAspectRatio="xMidYMid meet" role="img">
      <defs>
        <clipPath id="clip-np-region">
          <ellipse cx="205" cy="186" rx="178" ry="120"/>
        </clipPath>
        <pattern id="hatch-npc" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#FF4D00" stroke-width="2" stroke-opacity="0.35"/>
        </pattern>
      </defs>
      <ellipse cx="205" cy="186" rx="178" ry="120" fill="rgba(10,54,157,0.08)"/>
      <ellipse cx="362" cy="122" rx="172" ry="104" fill="rgba(15,23,42,0.05)"/>
      <g clip-path="url(#clip-np-region)">
        <ellipse cx="362" cy="122" rx="172" ry="104" fill="rgba(255,77,0,0.2)"/>
        <ellipse cx="362" cy="122" rx="172" ry="104" fill="url(#hatch-npc)"/>
      </g>
      <ellipse cx="205" cy="186" rx="178" ry="120" fill="none" stroke="#0A369D" stroke-width="2.8"/>
      <ellipse cx="362" cy="122" rx="172" ry="104" fill="none" stroke="#0F172A" stroke-width="2.4" stroke-dasharray="7 4"/>
      <g clip-path="url(#clip-np-region)">
        <ellipse cx="362" cy="122" rx="172" ry="104" fill="none" stroke="#FF4D00" stroke-width="3.2"/>
      </g>
      <ellipse cx="166" cy="248" rx="90" ry="40" fill="#0A369D" stroke="#06205E" stroke-width="2"/>

      <text x="58" y="132" font-family="JetBrains Mono,monospace" font-size="17" font-weight="700" fill="#0A369D">NP</text>
      <text x="58" y="150" font-family="Plus Jakarta Sans,sans-serif" font-size="11.5" font-weight="600" fill="#475569">Verificable en</text>
      <text x="58" y="165" font-family="Plus Jakarta Sans,sans-serif" font-size="11.5" font-weight="600" fill="#475569">tiempo polinomial</text>

      <text x="456" y="84" font-family="JetBrains Mono,monospace" font-size="14.5" font-weight="700" fill="#0F172A" text-anchor="middle">NP-DIFÍCIL</text>
      <text x="456" y="102" font-family="Plus Jakarta Sans,sans-serif" font-size="11.5" font-weight="600" fill="#475569" text-anchor="middle">Optimización:</text>
      <text x="456" y="117" font-family="Plus Jakarta Sans,sans-serif" font-size="11.5" font-weight="600" fill="#475569" text-anchor="middle">mín VC, mín TSP</text>

      <rect x="212" y="116" width="144" height="58" rx="6" fill="rgba(255,255,255,0.96)" stroke="#FF4D00" stroke-width="1.8"/>
      <text x="284" y="135" font-family="JetBrains Mono,monospace" font-size="12.5" font-weight="700" fill="#FF4D00" text-anchor="middle">NP-COMPLETO</text>
      <text x="284" y="151" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="700" fill="#0F172A" text-anchor="middle">NP ∩ NP-DIFÍCIL</text>
      <text x="284" y="166" font-family="Plus Jakarta Sans,sans-serif" font-size="10.5" font-weight="600" fill="#475569" text-anchor="middle">VC y TSP (decisión)</text>

      <text x="166" y="244" font-family="JetBrains Mono,monospace" font-size="16" font-weight="700" fill="#FFFFFF" text-anchor="middle">P · O(nᵏ)</text>
      <text x="166" y="262" font-family="Plus Jakarta Sans,sans-serif" font-size="11.5" font-weight="600" fill="#E2E8F0" text-anchor="middle">Ordenar, MST (Prim)</text>
    </svg>
  </div>
  <div class="col-stack map-stack">
    <div class="card">
      <div class="card-head"><span class="tag">Clase P · Fáciles de resolver</span><span class="step-num">01</span></div>
      <p>Se resuelven en tiempo polinomial <span class="tex-inline" data-tex="O(n^k)"><math><mi>O</mi><mo>(</mo><msup><mi>n</mi><mi>k</mi></msup><mo>)</mo></math></span>: ordenar, camino mínimo y <b>MST (Prim)</b>. Responden en milisegundos incluso con miles de datos; el MST será nuestra base para TSP.</p>
    </div>
    <div class="card">
      <div class="card-head"><span class="tag">Clase NP · Fáciles de verificar</span><span class="step-num">02</span></div>
      <p><b>Analogía (Sudoku):</b> resolverlo cuesta mucho, pero comprobar una solución propuesta toma tiempo polinomial. Todo <span class="tex-inline" data-tex="\\text{{P}} \\subseteq \\text{{NP}}"><math><mi mathvariant="normal">P</mi><mo>⊆</mo><mi mathvariant="normal">NP</mi></math></span>, pero sigue abierto si <span class="tex-inline" data-tex="\\text{{P}} = \\text{{NP}}"><math><mi mathvariant="normal">P</mi><mo>=</mo><mi mathvariant="normal">NP</mi></math></span>.</p>
    </div>
    <div class="card darkcard">
      <div class="card-head"><span class="tag">NP-completo y NP-difícil</span><span class="step-num">03</span></div>
      <p>Los más difíciles de NP en decisión (<b>VC y TSP</b>); hallar el mínimo exacto es <b>NP-difícil</b>. Si uno solo tuviera algoritmo rápido, todo NP sería fácil (<span class="tex-inline" data-tex="\\text{{P}} = \\text{{NP}}"><math><mi mathvariant="normal">P</mi><mo>=</mo><mi mathvariant="normal">NP</mi></math></span>).</p>
    </div>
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
    <div class="card-head"><span class="tag">Solución exacta</span><span class="step-num">01</span></div>
    <div class="card-main">
      <h3>Fuerza Bruta</h3>
      <p>Siempre encuentra el óptimo <span class="tex-inline" data-tex="C^*"><math><msup><mi>C</mi><mo>*</mo></msup></math></span>, pero prueba demasiadas combinaciones:</p>
      <ul>
        <li>Vertex Cover: hasta <span class="tex-inline" data-tex="2^n"><math><msup><mn>2</mn><mi>n</mi></msup></math></span> subconjuntos</li>
        <li>TSP: <span class="tex-inline" data-tex="(n - 1)!"><math><mo>(</mo><mi>n</mi><mo>−</mo><mn>1</mn><mo>)</mo><mo>!</mo></math></span> recorridos</li>
      </ul>
      <div class="callout"><b>Escala real:</b> con <span class="tex-inline" data-tex="n = 20"><math><mi>n</mi><mo>=</mo><mn>20</mn></math></span> en VC hay más de <b>1 millón</b> de subconjuntos; en TSP con <span class="tex-inline" data-tex="n = 13"><math><mi>n</mi><mo>=</mo><mn>13</mn></math></span> ya superan los <b>479 millones</b> de rutas.</div>
    </div>
    <div class="card-foot">Exacta, pero exponencial o factorial.</div>
  </div>
  <div class="card featured">
    <div class="card-head"><span class="tag" style="color:var(--accent-soft)">Nuestra alternativa</span><span class="step-num">02</span></div>
    <div class="card-main">
      <h3>Algoritmo 2-Aproximado</h3>
      <p>No garantiza el óptimo exacto, pero corre en <b>tiempo polinomial</b> y asegura matemáticamente que el costo <span class="tex-inline" data-tex="C"><math><mi>C</mi></math></span> nunca pasa del doble del óptimo:</p>
      <div class="formula tex-display" data-tex="\\frac{{C}}{{C^*}} \\le 2"><math display="block"><mfrac><mi>C</mi><msup><mi>C</mi><mo>*</mo></msup></mfrac><mo>≤</mo><mn>2</mn></math></div>
      <div class="callout"><b>Qué garantiza:</b> si el óptimo vale 100, nuestra respuesta puede costar 115 o 150, pero <b>jamás</b> pasará de 200 — y termina en milisegundos.</div>
    </div>
    <div class="card-foot" style="color:#FFD2BD">Velocidad polinomial + garantía demostrada.</div>
  </div>
</div>
</div>
<div class="top bot"><span>Fundamentos · Factor de aproximación</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 2 (Slides 04 - 07) ==================== -->

<section class="slide cream" data-block="Integrante 2 · Vertex Cover" data-title="Sección: Vertex Cover" data-time="2:00–2:10" data-note="Transición rápida (10 segundos) para anunciar el primer problema: Vertex Cover, destacando el salto de O(2^n · E) en fuerza bruta a O(V + E) con la 2-aproximación.">
<div class="top"><span>Problema 01 · Vertex Cover</span><span class="pill hot">Integrante 2</span></div>
<div class="hero">
<div class="giant sec-title"><span class="giant-left">Vertex</span><span class="giant-right">Cover</span></div>
<svg class="sculpt" viewBox="0 0 400 400" fill="none" aria-hidden="true">
  <g stroke="#0F172A" stroke-width="5" stroke-opacity="0.72">
    <line x1="90" y1="95" x2="220" y2="65"/><line x1="90" y1="95" x2="115" y2="275"/>
    <line x1="220" y1="65" x2="115" y2="275"/><line x1="220" y1="65" x2="310" y2="165"/>
    <line x1="115" y1="275" x2="265" y2="305"/><line x1="310" y1="165" x2="265" y2="305"/>
    <line x1="220" y1="65" x2="265" y2="305"/>
  </g>
  <line x1="220" y1="65" x2="115" y2="275" stroke="#FF4D00" stroke-width="7"/>
  <line x1="310" y1="165" x2="265" y2="305" stroke="#FF4D00" stroke-width="7"/>
  <circle cx="90" cy="95" r="22" fill="#F6F4EC" stroke="#0F172A" stroke-width="4"/>
  <circle cx="220" cy="65" r="26" fill="#FF4D00" stroke="#0F172A" stroke-width="4"/>
  <circle cx="115" cy="275" r="26" fill="#FF4D00" stroke="#0F172A" stroke-width="4"/>
  <circle cx="310" cy="165" r="24" fill="#0A369D" stroke="#0F172A" stroke-width="4"/>
  <circle cx="265" cy="305" r="24" fill="#0A369D" stroke="#0F172A" stroke-width="4"/>
</svg>
<div class="caption"><strong>COBERTURA MÍNIMA DE VÉRTICES</strong><br>Elegir el menor grupo de nodos que toque todas las aristas de <span class="tex-inline" data-tex="G = (V, E)"><math><mi>G</mi><mo>=</mo><mo>(</mo><mi>V</mi><mo>,</mo><mi>E</mi><mo>)</mo></math></span> con garantía <span class="acc tex-inline" data-tex="|C| \\le 2\\,|C^*|"><math><mo>|</mo><mi>C</mi><mo>|</mo><mo>≤</mo><mn>2</mn><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></math></span>.</div>
<div class="kpi">
  <div><div class="num">O(V+E)</div><div class="kl">2-Aproximación</div></div>
  <div><div class="num">O(2ⁿ·E)</div><div class="kl">Fuerza bruta</div></div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Bloque 1</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 2 · Vertex Cover" data-title="Problema Vertex Cover" data-time="2:10–2:40" data-note="Explicar el problema con la analogía de cámaras en cruces de pasillos o monitores en routers: queremos cubrir todas las aristas usando la menor cantidad posible de vértices.">
<div class="top"><span>Vertex Cover</span><span class="pill">Integrante 2</span></div>
<div class="body">
<h2>Problema <span class="acc">Vertex Cover</span></h2>
<div class="g2">
  <div class="card">
    <div class="card-head"><span class="tag">Definición y notación</span><span class="step-num">01</span></div>
    <div class="card-main">
      <h3>Cobertura mínima de vértices</h3>
      <div class="formula tex-display" data-tex="\\forall (u, v) \\in E :\\; u \\in C \\;\\lor\\; v \\in C"><math display="block"><mo>∀</mo><mo>(</mo><mi>u</mi><mo>,</mo><mi>v</mi><mo>)</mo><mo>∈</mo><mi>E</mi><mo>:</mo><mi>u</mi><mo>∈</mo><mi>C</mi><mo>∨</mo><mi>v</mi><mo>∈</mo><mi>C</mi></math></div>
      <div class="glossary">
        <div class="g-item"><b><span class="tex-inline" data-tex="V"><math><mi>V</mi></math></span>:</b> conjunto de vértices del grafo.</div>
        <div class="g-item"><b><span class="tex-inline" data-tex="E"><math><mi>E</mi></math></span>:</b> aristas <span class="tex-inline" data-tex="(u, v)"><math><mo>(</mo><mi>u</mi><mo>,</mo><mi>v</mi><mo>)</mo></math></span> entre dos vértices.</div>
        <div class="g-item"><b><span class="tex-inline" data-tex="E'"><math><msup><mi>E</mi><mo>′</mo></msup></math></span>:</b> aristas aún sin cubrir en el bucle.</div>
        <div class="g-item"><b><span class="tex-inline" data-tex="C"><math><mi>C</mi></math></span> (<span class="tex-inline" data-tex="|C|"><math><mo>|</mo><mi>C</mi><mo>|</mo></math></span>):</b> cobertura construida y su tamaño.</div>
        <div class="g-item wide"><b><span class="tex-inline" data-tex="k = |A|"><math><mi>k</mi><mo>=</mo><mo>|</mo><mi>A</mi><mo>|</mo></math></span>:</b> número de aristas elegidas (= iteraciones del bucle).</div>
        <div class="g-item wide"><b>Óptimo (<span class="tex-inline" data-tex="|C^*|"><math><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></math></span>):</b> cobertura mínima posible. En grafos grandes es NP-difícil (el 2-aprox no la calcula; solo la hallamos por fuerza bruta en instancias pequeñas para medir la razón).</div>
      </div>
    </div>
  </div>
  <div class="card">
    <div class="card-head"><span class="tag">Ejemplo intuitivo</span><span class="step-num">02</span></div>
    <div class="card-main">
      <h3>Vigilar todos los enlaces</h3>
      <ul>
        <li>Imagina un museo donde los <b>vértices (<span class="tex-inline" data-tex="V"><math><mi>V</mi></math></span>)</b> son cruces y las <b>aristas (<span class="tex-inline" data-tex="E"><math><mi>E</mi></math></span>)</b> son pasillos.</li>
        <li>Queremos poner la menor cantidad de cámaras (<span class="tex-inline" data-tex="|C|"><math><mo>|</mo><mi>C</mi><mo>|</mo></math></span>) en cruces para vigilar <b>todos</b> los pasillos.</li>
        <li><b>Uso en redes:</b> instalar monitores de tráfico en la menor cantidad de <i>routers</i> para supervisar todos los enlaces.</li>
      </ul>
      <div class="callout"><b>Por qué está en NP:</b> dada una propuesta <span class="tex-inline" data-tex="C"><math><mi>C</mi></math></span>, basta revisar cada arista una vez en <span class="tex-inline" data-tex="O(E)"><math><mi>O</mi><mo>(</mo><mi>E</mi><mo>)</mo></math></span> para verificar si cubre todo el grafo.</div>
    </div>
    <div class="card-foot">Hallar el mínimo es difícil, pero aproximarlo cuesta <span class="tex-inline" data-tex="O(V+E)"><math><mi>O</mi><mo>(</mo><mi>V</mi><mo>+</mo><mi>E</mi><mo>)</mo></math></span>.</div>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Definición</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 2 · Vertex Cover" data-title="Algoritmo 2-aproximado de Vertex Cover" data-time="2:35–3:15" data-note="Explicar el algoritmo a la izquierda y luego usar los botones Paso ▶ dentro del bloque de código derecho para hacer un seguimiento en vivo sobre el grafo de 6 nodos.">
<div class="top"><span>Vertex Cover</span><span class="pill">Integrante 2</span></div>
<div class="body">
<h2>Algoritmo <span class="acc">2-aproximado</span></h2>
<div class="g2">
  <div class="card">
    <div class="card-head"><span class="tag">Idea del algoritmo</span><span class="step-num">O(V+E)</span></div>
    <div class="card-main">
      <h3>Arista por arista</h3>
      <p class="small">Toma cualquier arista sin vigilar y asegura ambos extremos de una vez:</p>
<pre>1. Empezar con C = ∅.
2. Mientras queden aristas sin cubrir:
     a) Elegir una arista (u, v).
     b) Agregar u y v a C.
     c) Eliminar todas las aristas que
        tocan a u o a v.
3. Devolver C.</pre>
      <div class="callout"><b>Truco del código:</b> en vez de borrar aristas de una lista, usamos <code>cubierto[x]</code>. Al marcar <code>u</code> y <code>v</code> en <code>True</code>, cualquier arista que los toque se salta en <span class="tex-inline" data-tex="O(1)"><math><mi>O</mi><mo>(</mo><mn>1</mn><mo>)</mo></math></span>.</div>
    </div>
    <div class="card-foot"><b>Complejidad:</b> recorre cada arista una sola vez → <span class="tex-inline" data-tex="O(V + E)"><math><mi>O</mi><mo>(</mo><mi>V</mi><mo>+</mo><mi>E</mi><mo>)</mo></math></span>.</div>
  </div>
  <div class="codebox" data-tracer="vc_apx">
    <div class="code-head"><span class="tag">Código Python · vertex_cover.py</span><span class="trace-badge" data-step-lbl>Paso 1 / 4</span></div>
    <div class="code-lines">
      <div class="cl" data-line="1"><span class="ln">01</span><span><span class="kw">def</span> <span class="fn">vertex_cover_2approx</span>(n, aristas):</span></div>
      <div class="cl" data-line="2"><span class="ln">02</span><span>    cubierto = [<span class="kw">False</span>] * n</span></div>
      <div class="cl" data-line="3"><span class="ln">03</span><span>    cobertura = set()</span></div>
      <div class="cl" data-line="4"><span class="ln">04</span><span>    elegidas = []</span></div>
      <div class="cl" data-line="5"><span class="ln">05</span><span>    <span class="kw">for</span> u, v <span class="kw">in</span> aristas:</span></div>
      <div class="cl" data-line="6"><span class="ln">06</span><span>        <span class="kw">if not</span> cubierto[u] <span class="kw">and not</span> cubierto[v]:</span></div>
      <div class="cl" data-line="7"><span class="ln">07</span><span>            cubierto[u] = cubierto[v] = <span class="kw">True</span></span></div>
      <div class="cl" data-line="8"><span class="ln">08</span><span>            cobertura.add(u); cobertura.add(v)</span></div>
      <div class="cl" data-line="9"><span class="ln">09</span><span>            elegidas.append((u, v))</span></div>
      <div class="cl" data-line="10"><span class="ln">10</span><span>    <span class="kw">return</span> cobertura, elegidas</span></div>
    </div>
    <div class="trace-bar">
      <div class="trace-top">
        <span class="trace-badge">Seguimiento interactivo</span>
        <div class="trace-nav">
          <button class="tbtn" data-dir="-1">◀ Ant</button>
          <button class="tbtn" data-dir="1">Sig ▶</button>
        </div>
      </div>
      <div class="trace-msg" data-msg></div>
      <div class="trace-vars" data-vars></div>
    </div>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · 2-Aproximación</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 2 · Vertex Cover" data-title="Demo paso a paso: Vertex Cover" data-time="3:15–4:00" data-note="Presionar los botones uno por uno: Inicio -> (B,C) -> (E,F) -> 2-Aprox (4 nodos) -> Óptimo (3 nodos). Resaltar que 4/3 = 1.33 <= 2. Dar pase al Integrante 3.">
<div class="top"><span>Vertex Cover</span><span class="pill hot">Demo interactiva · Integrante 2</span></div>
<div class="body">
<h2>Ejemplo <span class="acc">paso a paso</span></h2>
<div class="g2c">
<div class="col-stack">
  <div class="card">
    <div class="card-head"><span class="tag">Seguimiento · 6 nodos, 7 aristas</span><span class="step-num">VC</span></div>
    <div class="card-main">
      <ul class="step-list" id="vc-list">
        <li data-vc-item="1"><b>Paso 1:</b> procesamos primero <b>(B, C)</b> → agregamos B y C, y eliminamos las 6 aristas incidentes a B o C.</li>
        <li data-vc-item="2"><b>Paso 2:</b> solo queda <b>(E, F)</b> → agregamos E y F; ya no quedan aristas sin cubrir.</li>
        <li data-vc-item="3"><b>Resultado 2-aprox:</b> &#123;B, C, E, F&#125; (<b>4 nodos</b>).</li>
        <li data-vc-item="4"><b>Óptimo real:</b> &#123;B, C, E&#125; (<b>3 nodos</b>).</li>
      </ul>
      <div class="callout"><b>¿Por qué sobró el nodo F?</b> Al elegir la arista <code>(E, F)</code> el algoritmo incluye <b>ambos extremos</b> sin verificar que <code>E</code> solo bastaba. Aun así cumple <span class="tex-inline" data-tex="|C| = 2|A| = 4 \\le 2|C^*| = 6"><math><mo>|</mo><mi>C</mi><mo>|</mo><mo>=</mo><mn>2</mn><mo>|</mo><mi>A</mi><mo>|</mo><mo>=</mo><mn>4</mn><mo>≤</mo><mn>2</mn><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo><mo>=</mo><mn>6</mn></math></span>.</div>
    </div>
    <div class="card-foot">Razón obtenida: <span class="tex-inline tex-accent" data-tex="\\frac{{4}}{{3}} = 1.33 \\le 2"><math><mfrac><mn>4</mn><mn>3</mn></mfrac><mo>=</mo><mn>1.33</mn><mo>≤</mo><mn>2</mn></math></span></div>
  </div>
</div>
<div class="stage">
<div class="lbl" id="vcs">Grafo original: 6 nodos, 7 aristas</div>
<svg viewBox="0 0 430 275" preserveAspectRatio="xMidYMid meet">
<g stroke="rgba(255,255,255,.45)" stroke-width="3.5">
<line id="e-ab" x1="80" y1="60" x2="210" y2="45"/><line id="e-ac" x1="80" y1="60" x2="90" y2="210"/><line id="e-bc" x1="210" y1="45" x2="90" y2="210"/><line id="e-bd" x1="210" y1="45" x2="235" y2="215"/><line id="e-be" x1="210" y1="45" x2="350" y2="85"/><line id="e-cd" x1="90" y1="210" x2="235" y2="215"/><line id="e-ef" x1="350" y1="85" x2="345" y2="220"/>
</g>
<g font-family="JetBrains Mono,Consolas,monospace" font-size="16" font-weight="bold" fill="#fff" text-anchor="middle" stroke-width="2.8">
<g id="n-a"><circle cx="80" cy="60" r="22" fill="#06205E" stroke="#fff"/><text x="80" y="66">A</text></g>
<g id="n-b"><circle cx="210" cy="45" r="22" fill="#06205E" stroke="#fff"/><text x="210" y="51">B</text></g>
<g id="n-c"><circle cx="90" cy="210" r="22" fill="#06205E" stroke="#fff"/><text x="90" y="216">C</text></g>
<g id="n-d"><circle cx="235" cy="215" r="22" fill="#06205E" stroke="#fff"/><text x="235" y="221">D</text></g>
<g id="n-e"><circle cx="350" cy="85" r="22" fill="#06205E" stroke="#fff"/><text x="350" y="91">E</text></g>
<g id="n-f"><circle cx="345" cy="220" r="22" fill="#06205E" stroke="#fff"/><text x="345" y="226">F</text></g>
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
<h2>¿Por qué <span class="acc tex-inline" data-tex="|C| \\le 2\\,|C^*|"><math><mo>|</mo><mi>C</mi><mo>|</mo><mo>≤</mo><mn>2</mn><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></math></span>?</h2>
<div class="formula tex-display" data-tex="|C| = 2k = 2\\,|A| \\le 2\\,|C^*| \\quad\\Longrightarrow\\quad \\frac{{|C|}}{{|C^*|}} \\le 2"><math display="block"><mo>|</mo><mi>C</mi><mo>|</mo><mo>=</mo><mn>2</mn><mi>k</mi><mo>=</mo><mn>2</mn><mo>|</mo><mi>A</mi><mo>|</mo><mo>≤</mo><mn>2</mn><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo><mo>⟹</mo><mfrac><mrow><mo>|</mo><mi>C</mi><mo>|</mo></mrow><mrow><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></mrow></mfrac><mo>≤</mo><mn>2</mn></math></div>
<div class="g3">
  <div class="card">
    <div class="card-head"><span class="tag">Paso 1 · Aristas separadas</span><span class="step-num">01</span></div>
    <div class="card-main">
      <h3>Ninguna comparte nodos</h3>
      <p>Sea <span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span> el conjunto de aristas que eligió el algoritmo. Como en cada paso borramos las aristas que tocan a <span class="tex-inline" data-tex="u"><math><mi>u</mi></math></span> y <span class="tex-inline" data-tex="v"><math><mi>v</mi></math></span>, <b>dos aristas de <span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span> nunca comparten un vértice</b>.</p>
      <div class="callout"><b>Visualízalo:</b> son como <i>palitos separados</i> que no se tocan. En la demo: <span class="tex-inline" data-tex="A = \\{{(B,C),\\,(E,F)\\}}"><math><mi>A</mi><mo>=</mo><mo>{{</mo><mo>(</mo><mi>B</mi><mo>,</mo><mi>C</mi><mo>)</mo><mo>,</mo><mo>(</mo><mi>E</mi><mo>,</mo><mi>F</mi><mo>)</mo><mo>}}</mo></math></span>.</div>
    </div>
    <div class="card-foot"><span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span> es un conjunto de aristas disjuntas.</div>
  </div>
  <div class="card">
    <div class="card-head"><span class="tag">Paso 2 · Mínimo del óptimo</span><span class="step-num">02</span></div>
    <div class="card-main">
      <h3><span class="tex-inline" data-tex="|C^*| \\ge |A|"><math><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo><mo>≥</mo><mo>|</mo><mi>A</mi><mo>|</mo></math></span></h3>
      <p>La solución óptima <span class="tex-inline" data-tex="C^*"><math><msup><mi>C</mi><mo>*</mo></msup></math></span> debe cubrir cada arista de <span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span>. Como no se tocan entre sí, un mismo vértice no puede cubrir dos aristas de <span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span>.</p>
      <div class="callout"><b>Por qué:</b> una sola cámara no puede tocar dos palitos separados; el óptimo necesita al menos <b>1 nodo por cada arista</b> de <span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span>.</div>
    </div>
    <div class="card-foot">Cota inferior: <span class="tex-inline" data-tex="|A| \\le |C^*|"><math><mo>|</mo><mi>A</mi><mo>|</mo><mo>≤</mo><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></math></span>.</div>
  </div>
  <div class="card darkcard">
    <div class="card-head"><span class="tag">Paso 3 · Conclusión</span><span class="step-num">03</span></div>
    <div class="card-main">
      <h3>A lo sumo el doble</h3>
      <p>Nuestro algoritmo agrega exactamente <b>2 nodos</b> por cada arista de <span class="tex-inline" data-tex="A"><math><mi>A</mi></math></span>, mientras el óptimo toma al menos <b>1</b>.</p>
      <div class="callout"><b>En nuestra demo:</b> <span class="tex-inline" data-tex="|A|=2"><math><mo>|</mo><mi>A</mi><mo>|</mo><mo>=</mo><mn>2</mn></math></span>, el óptimo tomó <span class="tex-inline" data-tex="|C^*|=3 \\ge 2"><math><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo><mo>=</mo><mn>3</mn><mo>≥</mo><mn>2</mn></math></span> y nosotros <span class="tex-inline" data-tex="|C|=4 \\le 6"><math><mo>|</mo><mi>C</mi><mo>|</mo><mo>=</mo><mn>4</mn><mo>≤</mo><mn>6</mn></math></span>.</div>
    </div>
    <div class="card-foot" style="color:var(--accent-soft)"><span class="tex-inline" data-tex="|C| = 2\\,|A| \\le 2\\,|C^*|"><math><mo>|</mo><mi>C</mi><mo>|</mo><mo>=</mo><mn>2</mn><mo>|</mo><mi>A</mi><mo>|</mo><mo>≤</mo><mn>2</mn><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></math></span></div>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Demostración formal</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 3 · Demostración VC" data-title="Fuerza bruta: Vertex Cover" data-time="5:00–5:50" data-note="Mostrar que para calcular la razón exacta necesitamos el óptimo real en instancias pequeñas, y usar los botones Sig ▶ del código para mostrar cómo prueba subconjuntos hasta hallar {{B,C,E}}.">
<div class="top"><span>Vertex Cover · Fuerza Bruta</span><span class="pill">Integrante 3</span></div>
<div class="body">
<h2>Fuerza bruta: <span class="acc">Vertex Cover</span></h2>
<div class="g2">
  <div class="card">
    <div class="card-head"><span class="tag">Cómo obtenemos el óptimo</span><span class="step-num">O(2ⁿ·E)</span></div>
    <div class="card-main">
      <h3>Búsqueda por tamaño creciente</h3>
      <ul>
        <li>Probamos los subconjuntos de vértices de tamaño <span class="tex-inline" data-tex="0, 1, 2, \\dots, n"><math><mn>0</mn><mo>,</mo><mn>1</mn><mo>,</mo><mn>2</mn><mo>,</mo><mo>…</mo><mo>,</mo><mi>n</mi></math></span> con <code>combinations</code>.</li>
        <li><b>Peor caso:</b> <span class="tex-inline" data-tex="O(2^n \\cdot E)"><math><mi>O</mi><mo>(</mo><msup><mn>2</mn><mi>n</mi></msup><mo>⋅</mo><mi>E</mi><mo>)</mo></math></span> (probado en <span class="tex-inline" data-tex="n = 4 \\text{{ a }} 18"><math><mi>n</mi><mo>=</mo><mn>4</mn><mtext> a </mtext><mn>18</mn></math></span>).</li>
        <li><b>Crecimiento exponencial:</b> en <span class="tex-inline" data-tex="n = 10"><math><mi>n</mi><mo>=</mo><mn>10</mn></math></span> son hasta <b>1,024</b> subconjuntos; en <span class="tex-inline" data-tex="n = 18"><math><mi>n</mi><mo>=</mo><mn>18</mn></math></span> suben a <b>262,144</b>.</li>
      </ul>
      <div class="callout"><b>¿Por qué en orden creciente?</b> Porque el <b>primer</b> subconjunto que logre cubrir todas las aristas es automáticamente el óptimo <span class="tex-inline" data-tex="C^*"><math><msup><mi>C</mi><mo>*</mo></msup></math></span>, sin necesidad de revisar tamaños mayores.</div>
    </div>
    <div class="card-foot">Con <span class="tex-inline" data-tex="n = 18"><math><mi>n</mi><mo>=</mo><mn>18</mn></math></span>: <b>{vc_last['tiempo_fb_ms']:.1f} ms</b> vs <b>{vc_last['tiempo_apx_ms']:.4f} ms</b>.</div>
  </div>
  <div class="codebox" data-tracer="vc_fb">
    <div class="code-head"><span class="tag">Código Python · vertex_cover.py</span><span class="trace-badge" data-step-lbl>Paso 1 / 3</span></div>
    <div class="code-lines">
      <div class="cl" data-line="1"><span class="ln">01</span><span><span class="kw">def</span> <span class="fn">vertex_cover_fuerza_bruta</span>(n, aristas):</span></div>
      <div class="cl" data-line="2"><span class="ln">02</span><span>    <span class="kw">for</span> tam <span class="kw">in</span> range(n + 1):</span></div>
      <div class="cl" data-line="3"><span class="ln">03</span><span>        <span class="kw">for</span> sub <span class="kw">in</span> itertools.combinations(range(n), tam):</span></div>
      <div class="cl" data-line="4"><span class="ln">04</span><span>            candidato = set(sub)</span></div>
      <div class="cl" data-line="5"><span class="ln">05</span><span>            <span class="kw">if</span> es_cobertura_valida(candidato, aristas):</span></div>
      <div class="cl" data-line="6"><span class="ln">06</span><span>                <span class="kw">return</span> candidato</span></div>
      <div class="cl" data-line="7"><span class="ln">07</span><span>    <span class="kw">return</span> set(range(n))</span></div>
    </div>
    <div class="trace-bar">
      <div class="trace-top">
        <span class="trace-badge">Seguimiento interactivo</span>
        <div class="trace-nav">
          <button class="tbtn" data-dir="-1">◀ Ant</button>
          <button class="tbtn" data-dir="1">Sig ▶</button>
        </div>
      </div>
      <div class="trace-msg" data-msg></div>
      <div class="trace-vars" data-vars></div>
    </div>
  </div>
</div>
</div>
<div class="top bot"><span>Vertex Cover · Comparación exacta</span><span class="counter navhint"></span></div>
</section>

<!-- ==================== INTEGRANTE 4 (Slides 10 - 13) ==================== -->

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Sección: TSP Métrico" data-time="5:50–6:00" data-note="Transición rápida (10 segundos) para anunciar el segundo problema: TSP Métrico, destacando el salto de O(n!) en fuerza bruta a O(V²) usando Prim + preorden.">
<div class="top"><span>Problema 02 · TSP Métrico</span><span class="pill hot">Integrante 4</span></div>
<div class="hero">
<div class="giant sec-title"><span class="giant-left">TSP</span><span class="giant-right">Métrico</span></div>
<svg class="sculpt" viewBox="0 0 400 400" fill="none" aria-hidden="true">
  <g stroke="#FFFFFF" stroke-opacity="0.24" stroke-width="2.5">
    <line x1="200" y1="55" x2="80" y2="155"/><line x1="200" y1="55" x2="325" y2="145"/>
    <line x1="200" y1="55" x2="125" y2="320"/><line x1="200" y1="55" x2="295" y2="310"/>
    <line x1="80" y1="155" x2="325" y2="145"/><line x1="80" y1="155" x2="295" y2="310"/>
    <line x1="325" y1="145" x2="125" y2="320"/>
  </g>
  <polygon points="200,55 325,145 295,310 125,320 80,155" fill="rgba(255,77,0,0.16)" stroke="#FF7833" stroke-width="6"/>
  <circle cx="200" cy="55" r="22" fill="#FF4D00" stroke="#FFFFFF" stroke-width="4"/>
  <circle cx="325" cy="145" r="19" fill="#06205E" stroke="#FFFFFF" stroke-width="4"/>
  <circle cx="295" cy="310" r="19" fill="#06205E" stroke="#FFFFFF" stroke-width="4"/>
  <circle cx="125" cy="320" r="19" fill="#06205E" stroke="#FFFFFF" stroke-width="4"/>
  <circle cx="80" cy="155" r="19" fill="#06205E" stroke="#FFFFFF" stroke-width="4"/>
</svg>
<div class="caption"><strong>PROBLEMA DEL VIAJANTE MÉTRICO</strong><br>Visitar todas las ciudades una sola vez y regresar al inicio con mínimo costo bajo desigualdad triangular (<span class="acc tex-inline" data-tex="c(H) \\le 2\\,c(H^*)"><math><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span>).</div>
<div class="kpi">
  <div><div class="num">O(V²)</div><div class="kl">MST + Preorden</div></div>
  <div><div class="num">O(n!)</div><div class="kl">Fuerza bruta</div></div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Bloque 2</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Problema TSP Métrico" data-time="6:00–6:35" data-note="Presentar el problema del viajante (visitar todas las ciudades y volver al inicio gastando lo mínimo) y explicar la desigualdad triangular con la frase intuitiva: ir directo nunca es más largo que dar un rodeo.">
<div class="top"><span>TSP Métrico</span><span class="pill">Integrante 4</span></div>
<div class="body">
<h2>Problema <span class="acc">TSP Métrico</span></h2>
<div class="g2">
  <div class="card">
    <div class="card-head"><span class="tag">Definición</span><span class="step-num">01</span></div>
    <div class="card-main">
      <h3>Problema del Viajante (TSP)</h3>
      <p>Dadas <span class="tex-inline" data-tex="n"><math><mi>n</mi></math></span> <b>ciudades</b> todas conectadas entre sí con distancias positivas, encontrar el recorrido cerrado (<b>ciclo hamiltoniano</b>) que visite cada ciudad una sola vez y regrese al inicio con el <b>menor costo total</b>.</p>
      <div class="callout"><b>Ejemplo cotidiano:</b> un repartidor que sale del almacén, entrega paquetes en <span class="tex-inline" data-tex="n"><math><mi>n</mi></math></span> destinos sin repetir ninguno y regresa gastando el menor recorrido posible.</div>
    </div>
    <div class="card-foot">Minimizar <span class="tex-inline" data-tex="c(H) = \\sum_{{i=0}}^{{n-1}} c(v_i, v_{{i+1}})"><math><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>=</mo><mo>∑</mo><mi>c</mi><mo>(</mo><msub><mi>v</mi><mi>i</mi></msub><mo>,</mo><msub><mi>v</mi><mrow><mi>i</mi><mo>+</mo><mn>1</mn></mrow></msub><mo>)</mo></math></span>.</div>
  </div>
  <div class="card featured">
    <div class="card-head"><span class="tag" style="color:var(--accent-soft)">¿Por qué «métrico»?</span><span class="step-num">02</span></div>
    <div class="card-main">
      <h3>Desigualdad triangular</h3>
      <div class="formula tex-display" data-tex="c(u, w) \\le c(u, v) + c(v, w)"><math display="block"><mi>c</mi><mo>(</mo><mi>u</mi><mo>,</mo><mi>w</mi><mo>)</mo><mo>≤</mo><mi>c</mi><mo>(</mo><mi>u</mi><mo>,</mo><mi>v</mi><mo>)</mo><mo>+</mo><mi>c</mi><mo>(</mo><mi>v</mi><mo>,</mo><mi>w</mi><mo>)</mo></math></div>
      <p>Significa que <b>ir directo de <span class="tex-inline" data-tex="u"><math><mi>u</mi></math></span> a <span class="tex-inline" data-tex="w"><math><mi>w</mi></math></span> nunca es más largo que pasar por otra ciudad <span class="tex-inline" data-tex="v"><math><mi>v</mi></math></span></b>.</p>
      <div class="callout"><b>Por qué es indispensable:</b> sin esta regla, un atajo directo podría ser más caro que dar la vuelta por el árbol y rompería la garantía de factor 2.</div>
    </div>
    <div class="card-foot" style="color:#FFD2BD">Se cumple siempre en mapas euclidianos 2D.</div>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Definición</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Algoritmo 2-aproximado de TSP (MST + Preorden)" data-time="6:30–7:10" data-note="Mostrar las 3 etapas y luego hacer clic en Sig ▶ en el código para recorrer en vivo cómo Prim arma el MST y el preorden construye el tour [1,2,3,4,5].">
<div class="top"><span>TSP Métrico</span><span class="pill">Integrante 4</span></div>
<div class="body">
<h2>Algoritmo <span class="acc">MST + Preorden</span></h2>
<div class="g2">
  <div class="card">
    <div class="card-head"><span class="tag">Tres pasos</span><span class="step-num">O(V²)</span></div>
    <div class="card-main">
      <h3>Del árbol mínimo al tour</h3>
      <p class="small">Reutilizamos un problema de clase <b>P</b> (el MST con Prim) y lo convertimos en ciclo:</p>
<pre>1. Elegir una ciudad inicial (raíz r).
2. Construir el Árbol de Expansión Mínima
   (MST) usando el algoritmo de Prim.
3. Recorrer el MST en preorden (DFS),
   visitando cada ciudad la primera vez
   que aparece, y volver a la raíz r.</pre>
      <div class="callout"><b>Cómo nacen los atajos:</b> al registrar cada ciudad solo la primera vez que la visita el DFS, ignoramos los retornos por el árbol y saltamos en línea recta a la siguiente ciudad nueva.</div>
    </div>
    <div class="card-foot"><b>Complejidad:</b> Prim <span class="tex-inline" data-tex="O(V^2)"><math><mi>O</mi><mo>(</mo><msup><mi>V</mi><mn>2</mn></msup><mo>)</mo></math></span> + preorden <span class="tex-inline" data-tex="O(V)"><math><mi>O</mi><mo>(</mo><mi>V</mi><mo>)</mo></math></span> → <span class="tex-inline" data-tex="O(V^2)"><math><mi>O</mi><mo>(</mo><msup><mi>V</mi><mn>2</mn></msup><mo>)</mo></math></span>.</div>
  </div>
  <div class="codebox" data-tracer="tsp_apx">
    <div class="code-head"><span class="tag">Código Python · tsp_metrico.py</span><span class="trace-badge" data-step-lbl>Paso 1 / 4</span></div>
    <div class="code-lines">
      <div class="cl" data-line="1"><span class="ln">01</span><span><span class="kw">def</span> <span class="fn">recorrido_preorden</span>(hijos, nodo, orden):</span></div>
      <div class="cl" data-line="2"><span class="ln">02</span><span>    orden.append(nodo)</span></div>
      <div class="cl" data-line="3"><span class="ln">03</span><span>    <span class="kw">for</span> vecino <span class="kw">in</span> hijos[nodo]:</span></div>
      <div class="cl" data-line="4"><span class="ln">04</span><span>        recorrido_preorden(hijos, vecino, orden)</span></div>
      <div class="cl" data-line="5"><span class="ln">05</span><span><span class="kw">def</span> <span class="fn">tsp_2approx</span>(dist, raiz=0):</span></div>
      <div class="cl" data-line="6"><span class="ln">06</span><span>    hijos, costo_mst = prim_mst(dist, raiz)</span></div>
      <div class="cl" data-line="7"><span class="ln">07</span><span>    tour = []</span></div>
      <div class="cl" data-line="8"><span class="ln">08</span><span>    recorrido_preorden(hijos, raiz, tour)</span></div>
      <div class="cl" data-line="9"><span class="ln">09</span><span>    costo_tour = costo_recorrido(tour, dist)</span></div>
      <div class="cl" data-line="10"><span class="ln">10</span><span>    <span class="kw">return</span> tour, costo_tour, costo_mst</span></div>
    </div>
    <div class="trace-bar">
      <div class="trace-top">
        <span class="trace-badge">Seguimiento interactivo</span>
        <div class="trace-nav">
          <button class="tbtn" data-dir="-1">◀ Ant</button>
          <button class="tbtn" data-dir="1">Sig ▶</button>
        </div>
      </div>
      <div class="trace-msg" data-msg></div>
      <div class="trace-vars" data-vars></div>
    </div>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · 2-Aproximación</span><span class="counter navhint"></span></div>
</section>

<section class="slide blue" data-block="Integrante 4 · TSP Métrico" data-title="Demo paso a paso: TSP Métrico" data-time="7:10–7:50" data-note="Hacer clic en los 4 botones: 1) MST (13.3), 2) Ida y vuelta (26.6), 3) Preorden con atajos (21.5), 4) Óptimo (17.3). Señalar cómo el atajo 3->4 ahorra camino. Dar pase al Integrante 5.">
<div class="top"><span>TSP Métrico</span><span class="pill hot">Demo interactiva · Integrante 4</span></div>
<div class="body">
<h2>Ejemplo <span class="acc">paso a paso</span></h2>
<div class="g2c">
<div class="col-stack">
  <div class="card">
    <div class="card-head"><span class="tag">Evolución del recorrido · 5 ciudades</span><span class="step-num">TSP</span></div>
    <div class="card-main">
      <ul class="step-list" id="ts-list">
        <li data-ts-item="0" class="active-step"><b>1. MST <span class="tex-inline" data-tex="T"><math><mi>T</mi></math></span>:</b> conecta las 5 ciudades con costo <b>13.3</b>.</li>
        <li data-ts-item="1"><b>2. Ida y vuelta <span class="tex-inline" data-tex="W"><math><mi>W</mi></math></span>:</b> recorre cada arista dos veces → <b>26.6</b>.</li>
        <li data-ts-item="2"><b>3. Preorden <span class="tex-inline" data-tex="H"><math><mi>H</mi></math></span>:</b> 1→2→3→4→5→1 usa atajos directos → <b>21.5</b>.</li>
        <li data-ts-item="3"><b>4. Óptimo <span class="tex-inline" data-tex="H^*"><math><msup><mi>H</mi><mo>*</mo></msup></math></span>:</b> 1→2→3→5→4→1 cuesta <b>17.3</b>.</li>
      </ul>
      <div class="callout"><b>Ahorro de los atajos:</b> <span class="tex-inline" data-tex="3 \\to 4"><math><mn>3</mn><mo>→</mo><mn>4</mn></math></span> cuesta <b>5.3</b> en vez de <b>9.9</b> (<span class="tex-inline" data-tex="3\\to 2\\to 1\\to 4"><math><mn>3</mn><mo>→</mo><mn>2</mn><mo>→</mo><mn>1</mn><mo>→</mo><mn>4</mn></math></span>) y <span class="tex-inline" data-tex="5 \\to 1"><math><mn>5</mn><mo>→</mo><mn>1</mn></math></span> cuesta <b>6.2</b> en vez de <b>6.7</b>.<br><b>Cadena real:</b> <span class="tex-inline" data-tex="13.3 \\le 17.3 \\le 21.5 \\le 26.6 \\le 34.6"><math><mn>13.3</mn><mo>≤</mo><mn>17.3</mn><mo>≤</mo><mn>21.5</mn><mo>≤</mo><mn>26.6</mn><mo>≤</mo><mn>34.6</mn></math></span>.</div>
    </div>
    <div class="card-foot">Razón obtenida: <span class="tex-inline tex-accent" data-tex="\\frac{{21.5}}{{17.3}} = 1.24 \\le 2"><math><mfrac><mn>21.5</mn><mn>17.3</mn></mfrac><mo>=</mo><mn>1.24</mn><mo>≤</mo><mn>2</mn></math></span></div>
  </div>
</div>
<div class="stage">
<div class="lbl" id="tss">Etapa 1: Árbol de expansión mínima T (costo = 13.3)</div>
<svg viewBox="0 0 430 275" preserveAspectRatio="xMidYMid meet">
  <g id="ts-mst" stroke="#FFFFFF" stroke-width="3.8">
    <line x1="85" y1="138" x2="185" y2="50"/><line x1="85" y1="138" x2="185" y2="226"/>
    <line x1="185" y1="50" x2="315" y2="58"/><line x1="185" y1="226" x2="320" y2="218"/>
  </g>
  <g font-family="JetBrains Mono,Consolas,monospace" font-size="13" fill="#DCE6FA" font-weight="bold">
    <text x="115" y="82">3.3</text><text x="115" y="202">3.3</text>
    <text x="246" y="40">3.3</text><text x="250" y="244">3.4</text>
  </g>
  <g id="ts-walk" opacity="0" fill="none" stroke="#5EEAD4" stroke-width="3" stroke-dasharray="6 4">
    <path d="M88 128 L182 42 L315 50 L315 66 L188 58 L98 138 L188 218 L320 210 L320 226 L182 234 L82 146"/>
  </g>
  <g id="ts-tour" opacity="0">
    <path d="M85 138 L185 50 L315 58 L185 226 L320 218 Z" fill="rgba(255,77,0,.16)" stroke="#FF7833" stroke-width="4" stroke-dasharray="8 5"/>
    <text x="260" y="138" font-family="JetBrains Mono,Consolas,monospace" font-size="12.5" font-weight="bold" fill="#FF8B53">atajo 3→4 (5.3)</text>
    <text x="190" y="172" font-family="JetBrains Mono,Consolas,monospace" font-size="12.5" font-weight="bold" fill="#FF8B53">atajo 5→1 (6.2)</text>
  </g>
  <g id="ts-opt" opacity="0">
    <path d="M85 138 L185 50 L315 58 L320 218 L185 226 Z" fill="rgba(94,234,212,.15)" stroke="#5EEAD4" stroke-width="4.2"/>
    <text x="332" y="142" font-family="JetBrains Mono,Consolas,monospace" font-size="12.5" font-weight="bold" fill="#5EEAD4">3→5 (4.0)</text>
  </g>
  <g font-family="JetBrains Mono,Consolas,monospace" font-size="15" font-weight="bold" fill="#fff" text-anchor="middle" stroke="#fff" stroke-width="2.6">
    <circle cx="85" cy="138" r="22" fill="#FF4D00"/><circle cx="185" cy="50" r="20" fill="#06205E"/><circle cx="315" cy="58" r="20" fill="#06205E"/><circle cx="185" cy="226" r="20" fill="#06205E"/><circle cx="320" cy="218" r="20" fill="#06205E"/>
    <g stroke="none"><text x="85" y="144">1</text><text x="185" y="56">2</text><text x="315" y="64">3</text><text x="185" y="232">4</text><text x="320" y="224">5</text></g>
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
<h2>¿Por qué <span class="acc tex-inline" data-tex="c(H) \\le 2\\,c(H^*)"><math><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span>?</h2>
<div class="formula tex-display" data-tex="c(H) \\le c(W) = 2\\,c(T) \\le 2\\,c(H^*) \\quad\\Longrightarrow\\quad \\frac{{c(H)}}{{c(H^*)}} \\le 2"><math display="block"><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>≤</mo><mi>c</mi><mo>(</mo><mi>W</mi><mo>)</mo><mo>=</mo><mn>2</mn><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo><mo>⟹</mo><mfrac><mrow><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo></mrow><mrow><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></mrow></mfrac><mo>≤</mo><mn>2</mn></math></div>
<div class="g3">
  <div class="card">
    <div class="card-head"><span class="tag">Paso 1 · MST vs óptimo</span><span class="step-num">01</span></div>
    <div class="card-main">
      <h3><span class="tex-inline" data-tex="c(T) \\le c(H^*)"><math><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>≤</mo><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span></h3>
      <p>Si al ciclo óptimo <span class="tex-inline" data-tex="H^*"><math><msup><mi>H</mi><mo>*</mo></msup></math></span> le quitamos una arista cualquiera, queda un árbol que conecta todas las ciudades. Como <span class="tex-inline" data-tex="T"><math><mi>T</mi></math></span> es el árbol <i>mínimo</i>, nunca cuesta más que <span class="tex-inline" data-tex="H^*"><math><msup><mi>H</mi><mo>*</mo></msup></math></span>.</p>
      <div class="callout"><b>Analogía del collar:</b> si abres el ciclo óptimo cortando 1 hilo, queda un árbol más barato. <i>(Demo: <span class="tex-inline" data-tex="13.3 \\le 17.3"><math><mn>13.3</mn><mo>≤</mo><mn>17.3</mn></math></span>).</i></div>
    </div>
    <div class="card-foot">Cota inferior: <span class="tex-inline" data-tex="c(T) \\le c(H^*)"><math><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>≤</mo><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span>.</div>
  </div>
  <div class="card">
    <div class="card-head"><span class="tag">Paso 2 · Recorrido doble</span><span class="step-num">02</span></div>
    <div class="card-main">
      <h3><span class="tex-inline" data-tex="c(W) = 2\\,c(T)"><math><mi>c</mi><mo>(</mo><mi>W</mi><mo>)</mo><mo>=</mo><mn>2</mn><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo></math></span></h3>
      <p>El recorrido completo <span class="tex-inline" data-tex="W"><math><mi>W</mi></math></span> del árbol <span class="tex-inline" data-tex="T"><math><mi>T</mi></math></span> pasa por cada arista exactamente <b>dos veces</b> (una de ida y otra de vuelta).</p>
      <div class="callout"><b>Por qué el doble:</b> como un árbol no tiene ciclos, toda rama que recorres de ida debes caminarla de regreso. <i>(Demo: <span class="tex-inline" data-tex="2 \\times 13.3 = 26.6"><math><mn>2</mn><mo>×</mo><mn>13.3</mn><mo>=</mo><mn>26.6</mn></math></span>).</i></div>
    </div>
    <div class="card-foot">Doble árbol: <span class="tex-inline" data-tex="c(W) = 2\\,c(T) \\le 2\\,c(H^*)"><math><mi>c</mi><mo>(</mo><mi>W</mi><mo>)</mo><mo>=</mo><mn>2</mn><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span>.</div>
  </div>
  <div class="card darkcard">
    <div class="card-head"><span class="tag">Paso 3 · Atajos</span><span class="step-num">03</span></div>
    <div class="card-main">
      <h3><span class="tex-inline" data-tex="c(H) \\le c(W)"><math><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>≤</mo><mi>c</mi><mo>(</mo><mi>W</mi><mo>)</mo></math></span></h3>
      <p>Al quedarnos solo con el preorden <span class="tex-inline" data-tex="H"><math><mi>H</mi></math></span>, reemplazamos desvíos por <b>atajos directos</b>. Por la desigualdad triangular el costo nunca sube.</p>
      <div class="callout"><b>Demo real:</b> el atajo <span class="tex-inline" data-tex="3 \\to 4"><math><mn>3</mn><mo>→</mo><mn>4</mn></math></span> cuesta <span class="tex-inline" data-tex="5.3"><math><mn>5.3</mn></math></span> en vez de <span class="tex-inline" data-tex="9.9"><math><mn>9.9</mn></math></span>, bajando el tour a <span class="tex-inline" data-tex="21.5 \\le 26.6 \\le 34.6"><math><mn>21.5</mn><mo>≤</mo><mn>26.6</mn><mo>≤</mo><mn>34.6</mn></math></span>.</div>
    </div>
    <div class="card-foot" style="color:var(--accent-soft)"><span class="tex-inline" data-tex="c(H) \\le 2\\,c(T) \\le 2\\,c(H^*)"><math><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span></div>
  </div>
</div>
</div>
<div class="top bot"><span>TSP Métrico · Demostración formal</span><span class="counter navhint"></span></div>
</section>

<section class="slide cream" data-block="Integrante 5 · Demostración TSP" data-title="Fuerza bruta: TSP Métrico" data-time="8:50–9:40" data-note="Mostrar cómo obtenemos el óptimo exacto del TSP y usar Sig ▶ en el código para recorrer cómo evalúa permutaciones hasta hallar 17.3. Dar pase al Integrante 6.">
<div class="top"><span>TSP Métrico · Fuerza Bruta</span><span class="pill">Integrante 5</span></div>
<div class="body">
<h2>Fuerza bruta: <span class="acc">TSP Métrico</span></h2>
<div class="g2">
  <div class="card">
    <div class="card-head"><span class="tag">Cómo obtenemos el óptimo</span><span class="step-num">O(n!)</span></div>
    <div class="card-main">
      <h3>Todas las permutaciones</h3>
      <ul>
        <li>Fijamos la ciudad <code>0</code> y generamos todas las <span class="tex-inline" data-tex="(n - 1)!"><math><mo>(</mo><mi>n</mi><mo>−</mo><mn>1</mn><mo>)</mo><mo>!</mo></math></span> permutaciones de las demás ciudades.</li>
        <li><b>Tiempo:</b> hay <span class="tex-inline" data-tex="(n - 1)!"><math><mo>(</mo><mi>n</mi><mo>−</mo><mn>1</mn><mo>)</mo><mo>!</mo></math></span> recorridos y cada costo toma <span class="tex-inline" data-tex="O(n)"><math><mi>O</mi><mo>(</mo><mi>n</mi><mo>)</mo></math></span>; total <span class="tex-inline" data-tex="O(n \\cdot (n - 1)!) = O(n!)"><math><mi>O</mi><mo>(</mo><mi>n</mi><mo>⋅</mo><mo>(</mo><mi>n</mi><mo>−</mo><mn>1</mn><mo>)</mo><mo>!</mo><mo>)</mo><mo>=</mo><mi>O</mi><mo>(</mo><mi>n</mi><mo>!</mo><mo>)</mo></math></span>.</li>
        <li><b>Explosión factorial:</b> <span class="tex-inline" data-tex="n=5 \\to 24"><math><mi>n</mi><mo>=</mo><mn>5</mn><mo>→</mo><mn>24</mn></math></span> rutas; <span class="tex-inline" data-tex="n=10 \\to 362{{,}}880"><math><mi>n</mi><mo>=</mo><mn>10</mn><mo>→</mo><mn>362,880</mn></math></span>; <span class="tex-inline" data-tex="n=13 \\to 479\\text{{M}}"><math><mi>n</mi><mo>=</mo><mn>13</mn><mo>→</mo><mn>479</mn><mtext>M</mtext></math></span>.</li>
      </ul>
      <div class="callout"><b>¿Por qué fijamos la ciudad 0?</b> Porque un ciclo es circular (<code>0→1→2→0</code> es igual a <code>1→2→0→1</code>); fijar el inicio evita repetir cada ciclo <span class="tex-inline" data-tex="n"><math><mi>n</mi></math></span> veces.</div>
    </div>
    <div class="card-foot">En <span class="tex-inline" data-tex="n = 10"><math><mi>n</mi><mo>=</mo><mn>10</mn></math></span> (362,880 ciclos): <b>{tsp_last['tiempo_fb_ms']:.1f} ms</b> vs <b>{tsp_last['tiempo_apx_ms']:.4f} ms</b>.</div>
  </div>
  <div class="codebox" data-tracer="tsp_fb">
    <div class="code-head"><span class="tag">Código Python · tsp_metrico.py</span><span class="trace-badge" data-step-lbl>Paso 1 / 4</span></div>
    <div class="code-lines">
      <div class="cl" data-line="1"><span class="ln">01</span><span><span class="kw">def</span> <span class="fn">tsp_fuerza_bruta</span>(dist):</span></div>
      <div class="cl" data-line="2"><span class="ln">02</span><span>    n = len(dist)</span></div>
      <div class="cl" data-line="3"><span class="ln">03</span><span>    mejor_costo = math.inf</span></div>
      <div class="cl" data-line="4"><span class="ln">04</span><span>    mejor_tour = []</span></div>
      <div class="cl" data-line="5"><span class="ln">05</span><span>    <span class="kw">for</span> perm <span class="kw">in</span> itertools.permutations(range(1, n)):</span></div>
      <div class="cl" data-line="6"><span class="ln">06</span><span>        tour = [0, *perm]</span></div>
      <div class="cl" data-line="7"><span class="ln">07</span><span>        costo = costo_recorrido(tour, dist)</span></div>
      <div class="cl" data-line="8"><span class="ln">08</span><span>        <span class="kw">if</span> costo &lt; mejor_costo:</span></div>
      <div class="cl" data-line="9"><span class="ln">09</span><span>            mejor_costo, mejor_tour = costo, tour</span></div>
      <div class="cl" data-line="10"><span class="ln">10</span><span>    <span class="kw">return</span> mejor_tour, mejor_costo</span></div>
    </div>
    <div class="trace-bar">
      <div class="trace-top">
        <span class="trace-badge">Seguimiento interactivo</span>
        <div class="trace-nav">
          <button class="tbtn" data-dir="-1">◀ Ant</button>
          <button class="tbtn" data-dir="1">Sig ▶</button>
        </div>
      </div>
      <div class="trace-msg" data-msg></div>
      <div class="trace-vars" data-vars></div>
    </div>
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
<div class="card table-wrap">
  <table>
    <thead><tr><th>Aspecto</th><th>Vertex Cover</th><th>TSP Métrico</th></tr></thead>
    <tbody>
      <tr><td><b>Fuerza bruta</b></td><td><span class="tex-inline" data-tex="O(2^n \\cdot E)"><math><mi>O</mi><mo>(</mo><msup><mn>2</mn><mi>n</mi></msup><mo>⋅</mo><mi>E</mi><mo>)</mo></math></span> · n={vc_last['n']} → {vc_last['tiempo_fb_ms']:.1f} ms</td><td><span class="tex-inline" data-tex="O(n!)"><math><mi>O</mi><mo>(</mo><mi>n</mi><mo>!</mo><mo>)</mo></math></span> · n={tsp_last['n']} → {tsp_last['tiempo_fb_ms']:.1f} ms</td></tr>
      <tr><td><b>2-Aproximación</b></td><td><span class="tex-inline" data-tex="O(V + E)"><math><mi>O</mi><mo>(</mo><mi>V</mi><mo>+</mo><mi>E</mi><mo>)</mo></math></span> · n={vc_last['n']} → {vc_last['tiempo_apx_ms']:.4f} ms</td><td><span class="tex-inline" data-tex="O(V^2)"><math><mi>O</mi><mo>(</mo><msup><mi>V</mi><mn>2</mn></msup><mo>)</mo></math></span> · n={tsp_last['n']} → {tsp_last['tiempo_apx_ms']:.4f} ms</td></tr>
      <tr><td><b>Base de la prueba</b></td><td><span class="tex-inline" data-tex="|C| = 2|A| \\le 2|C^*|"><math><mo>|</mo><mi>C</mi><mo>|</mo><mo>=</mo><mn>2</mn><mo>|</mo><mi>A</mi><mo>|</mo><mo>≤</mo><mn>2</mn><mo>|</mo><msup><mi>C</mi><mo>*</mo></msup><mo>|</mo></math></span></td><td><span class="tex-inline" data-tex="c(H) \\le 2\\,c(T) \\le 2\\,c(H^*)"><math><mi>c</mi><mo>(</mo><mi>H</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>≤</mo><mn>2</mn><mi>c</mi><mo>(</mo><msup><mi>H</mi><mo>*</mo></msup><mo>)</mo></math></span></td></tr>
      <tr><td><b>Razón experimental</b></td><td>Media 1.39 – 1.77 · Máx <b>{vc_max:.2f}</b></td><td>Media 1.04 – 1.19 · Máx <b>{tsp_max:.2f}</b></td></tr>
    </tbody>
  </table>
</div>
<div class="g3">
  <div class="card">
    <div class="card-head"><span class="tag">1. Garantía</span><span class="step-num">01</span></div>
    <div class="card-main">
      <h3>Cota <span class="tex-inline" data-tex="\\le 2"><math><mo>≤</mo><mn>2</mn></math></span> verificada</h3>
      <p>Demostramos y comprobamos en <b>{total_inst} instancias reales</b> que ningún algoritmo supera el factor 2.</p>
    </div>
  </div>
  <div class="card">
    <div class="card-head"><span class="tag">2. Velocidad</span><span class="step-num">02</span></div>
    <div class="card-main">
      <h3>De exponencial a ms</h3>
      <p>Pasamos de tiempos exponenciales y factoriales a fracciones de milisegundo.</p>
    </div>
  </div>
  <div class="card featured">
    <div class="card-head"><span class="tag" style="color:var(--accent-soft)">3. Práctica</span><span class="step-num">03</span></div>
    <div class="card-main">
      <h3>Mejor que el peor caso</h3>
      <p>En la práctica la razón promedio queda muy debajo de 2. Verificable con <code>python3 demo.py</code>.</p>
    </div>
  </div>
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
  <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,.3);padding-bottom:12px">
    <strong style="font-family:var(--font-title);font-weight:400;text-transform:uppercase;letter-spacing:.02em;font-size:28px">Índice de diapositivas (18 slides · 6 integrantes)</strong>
    <button class="btn" id="closeOv">Cerrar (G / Esc)</button>
  </div>
  <div class="ov-grid" id="ovGrid"></div>
</div>

<script>
// ---- Renderizado LaTeX con KaTeX (si hay red; si no, queda el MathML nativo) ----
function renderMath() {{
  if (!window.katex) return;
  document.querySelectorAll('[data-tex]').forEach(el => {{
    const displayMode = el.classList.contains('tex-display');
    try {{
      window.katex.render(el.dataset.tex, el, {{ displayMode, throwOnError: false }});
    }} catch (_) {{}}
  }});
}}
if (document.readyState === 'complete') renderMath();
else window.addEventListener('load', renderMath);

// ---- Navegación de diapositivas ----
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
  if (e.target.closest('.btn, .tbtn, .trace-bar, .code-lines, .notes-drawer, .counter')) return;
  show(e.clientX > innerWidth / 2 ? cur + 1 : cur - 1);
}});
show(0);

// ---- Seguimiento interactivo paso a paso en los 4 bloques de código ----
const TRACES = {{
  vc_apx: [
    {{
      lines: [2, 3, 4],
      msg: 'Inicializa todos los vértices sin cubrir y conjuntos vacíos para la cobertura y las aristas elegidas.',
      vars: 'cobertura = {{}} · elegidas = [] · cubierto = [F, F, F, F, F, F]'
    }},
    {{
      lines: [5, 6, 7, 8, 9],
      msg: 'Llega la arista (B, C): ninguno está cubierto → agrega B y C y los marca en True.',
      vars: '(u,v) = (B,C) → cobertura = {{B, C}} · elegidas = [(B,C)]'
    }},
    {{
      lines: [5, 6],
      msg: 'Las siguientes 5 aristas ((A,B), (A,C), (B,D), (B,E), (C,D)) ya tocan B o C → la condición es False y se saltan.',
      vars: 'Se omiten en O(1) sin borrar listas · cobertura = {{B, C}}'
    }},
    {{
      lines: [6, 7, 8, 9, 10],
      msg: 'Llega (E, F): ninguno cubierto → agrega E y F. Termina el bucle y devuelve 4 nodos.',
      vars: 'return cobertura = {{B, C, E, F}} (|C| = 4) · |A| = 2'
    }}
  ],
  vc_fb: [
    {{
      lines: [2, 3],
      msg: 'Empieza probando subconjuntos chicos: tam = 0, 1 y 2. Ninguno cubre las 7 aristas.',
      vars: 'tam = 0, 1, 2 → es_cobertura_valida(...) = False'
    }},
    {{
      lines: [2, 3, 4],
      msg: 'Sube a tam = 3: combinations() genera ternas de nodos como {{A,B,C}}, {{A,B,D}}, ..., {{B,C,E}}.',
      vars: 'tam = 3 · candidato = {{B, C, E}}'
    }},
    {{
      lines: [5, 6],
      msg: '{{B, C, E}} toca las 7 aristas → es_cobertura_valida da True y retorna de inmediato el óptimo.',
      vars: 'return C* = {{B, C, E}} (|C*| = 3, mínimo garantizado)'
    }}
  ],
  tsp_apx: [
    {{
      lines: [5, 6],
      msg: 'Prim construye el árbol mínimo desde la ciudad 1 (índice 0) en O(V²).',
      vars: 'hijos = {{1:[2,4], 2:[3], 4:[5]}} · costo_mst = 13.3'
    }},
    {{
      lines: [1, 2, 3, 4, 8],
      msg: 'El preorden entra por la raíz 1 y baja primero por la rama izquierda (1 → 2 → 3).',
      vars: 'tour = [1, 2, 3]'
    }},
    {{
      lines: [2, 3, 4],
      msg: 'Al terminar en 3 retrocede a 1 y visita la rama derecha (4 → 5), creando el atajo directo 3 → 4.',
      vars: 'tour = [1, 2, 3, 4, 5] (atajo 3→4: 5.3 en vez de 9.9)'
    }},
    {{
      lines: [9, 10],
      msg: 'costo_recorrido suma el ciclo cerrando 5 → 1 y retorna el tour 2-aproximado.',
      vars: 'costo_tour = 21.5 ≤ 2 × 13.3 = 26.6'
    }}
  ],
  tsp_fb: [
    {{
      lines: [2, 3, 4],
      msg: 'Fija la ciudad inicial en 0 y arranca mejor_costo en infinito para guardar el mínimo.',
      vars: 'n = 5 · mejor_costo = ∞ · mejor_tour = []'
    }},
    {{
      lines: [5, 6, 7],
      msg: 'Recorre cada permutación de las ciudades restantes: ej. [1, 2, 3, 4, 5] da costo 21.5.',
      vars: 'tour = [1, 2, 3, 4, 5] → costo = 21.5 · mejor_costo = 21.5'
    }},
    {{
      lines: [7, 8, 9],
      msg: 'Al evaluar [1, 2, 3, 5, 4], su costo 17.3 mejora el récord anterior → actualiza mejor_tour.',
      vars: '17.3 < 21.5 → mejor_costo = 17.3 · mejor_tour = [1, 2, 3, 5, 4]'
    }},
    {{
      lines: [10],
      msg: 'Tras evaluar todas las (n − 1)! permutaciones, devuelve el ciclo hamiltoniano óptimo.',
      vars: 'return ([1, 2, 3, 5, 4], 17.3) · evaluadas: 4! = 24'
    }}
  ]
}};

document.querySelectorAll('[data-tracer]').forEach(box => {{
  const steps = TRACES[box.dataset.tracer];
  if (!steps) return;
  let idx = 0;
  const lines = Array.from(box.querySelectorAll('.cl'));
  const lbl = box.querySelector('[data-step-lbl]');
  const msg = box.querySelector('[data-msg]');
  const vars = box.querySelector('[data-vars]');

  function paint() {{
    const st = steps[idx];
    lbl.textContent = `Paso ${{idx + 1}} / ${{steps.length}}`;
    msg.textContent = st.msg;
    vars.textContent = st.vars;
    lines.forEach(el => {{
      const ln = +el.dataset.line;
      const active = st.lines.includes(ln);
      el.classList.toggle('hl', active);
      el.classList.toggle('dim', !active);
    }});
  }}

  box.querySelectorAll('.tbtn').forEach(btn => btn.addEventListener('click', e => {{
    e.stopPropagation();
    idx = (idx + (+btn.dataset.dir) + steps.length) % steps.length;
    paint();
  }}));
  paint();
}});

// ---- Demo interactiva 1: Vertex Cover ----
const E = ['e-bc','e-ab','e-ac','e-bd','e-be','e-cd','e-ef'];
const N = ['a','b','c','d','e','f'];
const dim = 'rgba(255,255,255,.12)', norm = 'rgba(255,255,255,.45)';
function setE(ids, c, w) {{
  ids.forEach(i => {{ const l = document.getElementById(i); l.setAttribute('stroke', c); l.setAttribute('stroke-width', w || 3.5); }});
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
  setE(E, norm); setN(N, '#06205E');
  document.getElementById('vcs').textContent = vcText[s];
  document.querySelectorAll('[data-vc-item]').forEach(li => {{
    const k = +li.dataset.vcItem;
    li.classList.toggle('active-step', s > 0 && s < 4 && k === s);
    li.classList.toggle('opt-step', s === 4 && k === 4);
  }});
  if (s === 1) {{ setE(['e-ab','e-ac','e-bd','e-be','e-cd'], dim); setE(['e-bc'], '#FF7833', 6); setN(['b','c'], '#FF4D00'); }}
  if (s === 2) {{ setE(['e-ab','e-ac','e-bc','e-bd','e-be','e-cd'], dim); setE(['e-ef'], '#FF7833', 6); setN(['b','c','e','f'], '#FF4D00'); }}
  if (s === 3) {{ setE(E, 'rgba(255,255,255,.26)', 3.5); setE(['e-bc','e-ef'], '#FF7833', 5); setN(['b','c','e','f'], '#FF4D00'); }}
  if (s === 4) {{ setE(E, 'rgba(94,234,212,.58)', 3.5); setN(['b','c','e'], '#0D9488'); }}
}}));

// ---- Demo interactiva 2: TSP Métrico ----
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
  document.querySelectorAll('[data-ts-item]').forEach(li => {{
    const k = +li.dataset.tsItem;
    li.classList.toggle('active-step', s < 3 && k === s);
    li.classList.toggle('opt-step', s === 3 && k === 3);
  }});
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
    print(f"Presentación generada: {n_slides} diapositivas ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
