# Algoritmos de Aproximación: Vertex Cover y TSP Métrico (ADA)

Trabajo final de **Análisis y Diseño de Algoritmos (ADA)** sobre clases de complejidad **P y NP** y **algoritmos de 2-aproximación** para problemas NP-completos / NP-difíciles.

- **Presentación online (GitHub Pages):** https://omarjr18.github.io/ada-algoritmos-aproximacion/
- **Presentación local:** abrir `index.html` (o `aproximacion_P_NP.html`) en cualquier navegador.
  - Teclas útiles: `←` / `→` o `Espacio` para navegar · `F` pantalla completa · `G` índice de diapositivas · `N` notas del expositor.

---

## Estructura del repositorio

```text
.
├── vertex_cover.py             # 2-aprox O(V+E), fuerza bruta O(2^n*E), casos ajustados y greedy por grado
├── tsp_metrico.py              # Prim O(V^2) + preorden, fuerza bruta O((n-1)!/2), caso ajustado y no métrico
├── experimentos.py             # Suite experimental reproducible (semillas fijas) -> resultados/
├── generar_graficas.py         # Genera 4 gráficas vectoriales SVG (Python puro, sin dependencias externas)
├── construir_presentacion.py   # Genera index.html y aproximacion_P_NP.html con tablas y SVGs reales
├── demo.py                     # Demo rápida en terminal (< 1 s) para la exposición
├── index.html                  # Presentación interactiva (21 diapositivas) — entrada de GitHub Pages
├── aproximacion_P_NP.html      # Copia autocontenida de la presentación
├── GUION_EXPOSICION.md         # Reparto para 6 integrantes (12 min exactos) + 10 preguntas de defensa
├── graficas/                   # Gráficas experimentales vectoriales (SVG)
│   ├── razon_vs_n.svg
│   ├── tiempo_vs_n.svg
│   ├── escalabilidad_polinomial.svg
│   └── casos_ajustados.svg
└── resultados/                 # Datos medidos (JSON + CSV)
    ├── resultados.json
    ├── vc_pequeno.csv
    ├── tsp_pequeno.csv
    ├── vc_escalabilidad.csv
    ├── tsp_escalabilidad.csv
    └── tsp_tight.csv
```

---

## Requisitos y ejecución rápida

Solo requiere **Python 3.10+** (no necesita instalar librerías externas como `matplotlib` ni `numpy`).

```bash
# 1. Clonar el repositorio
git clone https://github.com/OmarJR18/ada-algoritmos-aproximacion.git
cd ada-algoritmos-aproximacion

# 2. Correr la demo rápida de consola (< 1 segundo)
python3 demo.py

# 3. Reproducir todos los benchmarks, gráficas y diapositivas desde cero (~10 s)
python3 experimentos.py
python3 generar_graficas.py
python3 construir_presentacion.py
```

---

## Resumen de resultados experimentales

Verificados sobre **371 instancias pequeñas** contra fuerza bruta exacta (0 violaciones de la cota $\rho \le 2$):

| Problema | Instancias exactas | Razón media | Razón máx. | Tiempo FB (máx. $n$) | Tiempo 2-aprox | Escalabilidad ($n$ grande) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Vertex Cover** | 195 grafos $G(n, 0.35)$, $n=4..20$ | `1.34 – 1.78` | `2.000` | `230.0 ms` ($n=20$) | `0.0094 ms` (**24,466×**) | $n=4{,}000 \to$ `1.02 ms` |
| **TSP Métrico** | 176 inst. euclidianas 2D, $n=4..11$ | `1.03 – 1.19` | `1.498` | `1,484.3 ms` ($n=11$) | `0.0394 ms` (**37,635×**) | $n=1{,}000 \to$ `117.0 ms` |

**Casos ajustados y contraejemplos verificados:**
- **Vertex Cover (matching $k K_2$ y estrella $K_{1,m}$):** alcanza exactamente $\rho = 2.000$.
- **Vertex Cover (greedy de mayor grado):** en la familia bipartita adversaria ($k=50, n=207$) entrega `157` nodos ($\ge 3.14\times$, rompe la cota 2), mientras nuestra 2-aprox entrega `98` ($\le 1.96\times$).
- **TSP Métrico (caso ajustado):** converge asintóticamente a $2 - 2/n$, llegando a `1.978` en $n=100$.
- **TSP sin desigualdad triangular ($n=4, M=1000$):** rompe la cota llegando a `244.68×`.

---

## Organización del equipo (6 integrantes · 12 min + 3 min preguntas)

Ver el detalle completo minuto a minuto y las 10 preguntas preparadas en [GUION_EXPOSICION.md](GUION_EXPOSICION.md).

| Integrante | Diapositivas | Tiempo | Tema asignado |
| :--- | :---: | :---: | :--- |
| **Integrante 1** | 01 – 03 | 2:00 | Portada, mapa P/NP/NP-completo/NP-difícil, Exacto vs Heurística vs Aproximación |
| **Integrante 2** | 04 – 07 | 2:10 | Factor $\rho$, definición VC, algoritmo 2-aprox $O(V+E)$ y demo interactiva VC |
| **Integrante 3** | 08 – 09 | 1:40 | Demostración formal VC ($\|C\| \le 2\|C^*\|$), caso ajustado y trampa del Greedy por grado |
| **Integrante 4** | 10 – 12 | 2:00 | Definición TSP métrico (desigualdad triangular), algoritmo MST+preorden $O(V^2)$ y demo TSP |
| **Integrante 5** | 13 – 15 | 1:50 | Demostración formal TSP ($c(H) \le 2c(H^*)$), no métrico, caso ajustado, Christofides e implementación Python |
| **Integrante 6** | 16 – 21 | 2:20 | Tablas reales, 4 gráficas experimentales, síntesis comparativa y demo en vivo (`demo.py`) |

---

## Guía rápida para colaboradores (cómo hacer cambios)

1. Actualiza tu copia local antes de editar:
   ```bash
   git pull origin main
   ```
2. Crea una rama para tu cambio (recomendado para evitar conflictos):
   ```bash
   git checkout -b feat/mi-mejora
   ```
3. Si modificas `experimentos.py`, `generar_graficas.py` o `construir_presentacion.py`, regenera la presentación antes de hacer commit:
   ```bash
   python3 construir_presentacion.py
   ```
4. Haz commit y sube tu rama para abrir un Pull Request (o haz push directo si tienes permisos de colaborador):
   ```bash
   git add .
   git commit -m "feat(presentacion): describir cambio"
   git push -u origin feat/mi-mejora
   ```
