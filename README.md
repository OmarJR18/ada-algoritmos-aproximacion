# Algoritmos de Aproximación: Vertex Cover y TSP Métrico (ADA)

Trabajo final de **Análisis y Diseño de Algoritmos (ADA)** sobre clases de complejidad **P y NP** y algoritmos de **2-aproximación**.

- **Presentación online (GitHub Pages):** https://omarjr18.github.io/ada-algoritmos-aproximacion/
- **Presentación local:** abrir `index.html` (o `aproximacion_P_NP.html`) en el navegador.
  - Teclas: `←` / `→` o `Espacio` para avanzar · `F` pantalla completa · `G` índice de diapositivas · `N` notas del expositor.

---

## Estructura del proyecto

```text
.
├── vertex_cover.py                     # 2-aprox O(V+E) y fuerza bruta con itertools.combinations
├── tsp_metrico.py                      # Prim O(V^2) + preorden y fuerza bruta con itertools.permutations
├── experimentos.py                     # Corre instancias pequeñas y guarda datos reales en resultados/
├── demo.py                             # Demo rápida en terminal (< 1 s)
├── index.html                          # Presentación interactiva (GitHub Pages)
├── aproximacion_P_NP.html              # Copia autocontenida de la presentación
├── GUION_EXPOSICION.md                 # Reparto simple para 6 integrantes (12 min) + 6 preguntas clave
├── scripts/                            # Herramientas internas de generación
│   ├── generar_graficas.py             # Genera las 2 gráficas SVG (razón vs n y tiempo vs n)
│   └── construir_presentacion.py       # Genera index.html y aproximacion_P_NP.html (18 diapositivas)
├── graficas/
│   ├── razon_vs_n.svg                  # Razón obtenida (aprox / óptimo) vs n
│   └── tiempo_vs_n.svg                 # Tiempo de ejecución (ms) vs n
└── resultados/
    ├── resultados.json
    ├── vc_resultados.csv
    └── tsp_resultados.csv
```

---

## Cómo ejecutar (solo requiere Python 3, sin librerías externas)

```bash
# Clonar el repositorio
git clone https://github.com/OmarJR18/ada-algoritmos-aproximacion.git
cd ada-algoritmos-aproximacion

# Demo rápida en consola (< 1 segundo)
python3 demo.py

# Reproducir experimentos, gráficas y diapositivas desde cero (~6 segundos)
python3 experimentos.py
python3 scripts/generar_graficas.py
python3 scripts/construir_presentacion.py
```

---

## Resumen de resultados reales (286 instancias verificadas)

| Problema | Instancias | Razón media | Razón máx. | Fuerza bruta (máx. $n$) | 2-Aproximación |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Vertex Cover** ($n = 4..18$) | 151 grafos | `1.39 – 1.77` | `2.000` | `235.0 ms` ($n = 18$) | `0.0075 ms` |
| **TSP Métrico** ($n = 4..10$) | 135 mapas 2D | `1.04 – 1.19` | `1.333` | `649.3 ms` ($n = 10$) | `0.0346 ms` |

Ninguna instancia superó el factor teórico $\rho = 2$.

---

## Reparto para los 6 integrantes (12 min)

Ver guion completo y respuestas cortas en [GUION_EXPOSICION.md](GUION_EXPOSICION.md).

| Integrante | Diapositivas | Tiempo | Tema |
| :--- | :---: | :---: | :--- |
| **1** | 01 – 03 | 2:00 | Portada, Mapa de Complejidad P vs. NP y por qué aproximar ($\le 2$) |
| **2** | 04 – 07 | 2:00 | Separador Vertex Cover, definición, algoritmo 2-aprox + trazador y demo |
| **3** | 08 – 09 | 1:50 | Demostración Vertex Cover ($\|C\| \le 2\|C^*\|$) y fuerza bruta VC + trazador |
| **4** | 10 – 13 | 2:00 | Separador TSP Métrico, definición/desigualdad triangular, MST+preorden y demo |
| **5** | 14 – 15 | 1:50 | Demostración TSP ($c(H) \le 2c(H^*)$) y fuerza bruta TSP + trazador |
| **6** | 16 – 18 | 2:20 | Gráfica 1 (Razón vs $n$), Gráfica 2 (Tiempo vs $n$) y conclusiones |
