# Guion de Exposición Grupal (12 min + 3 min Preguntas)

**Tema:** Algoritmos de aproximación (*approximation algorithms*): Vertex Cover y TSP métrico  
**Presentación:** `aproximacion_P_NP.html` (21 diapositivas · 4 bloques modulares)  
**Controles en pantalla:** `←` / `→` o `Espacio` para navegar · `F` pantalla completa · `G` índice rápido (ideal en preguntas) · `N` ver/ocultar notas del expositor.

---

## 1. Reparto para 6 integrantes (~2:00 min por persona)

Con 6 expositores, las 21 diapositivas se dividen en **6 tramos equilibrados de ~2 minutos** (total **12:00 min exactos**) para que cada integrante tenga protagonismo técnico claro (teoría, algoritmo/demo, demostración o resultados):

| Integrante | Tramo y Enfoque | Diapositivas | Tiempo | Minutaje |
| :--- | :--- | :---: | :---: | :---: |
| **Integrante 1** | **Fundamentos P y NP:** Portada, mapa P/NP/NP-completo/NP-difícil, Exacto vs Heurística vs Aproximación | 01 – 03 | 2:00 | `0:00 – 2:00` |
| **Integrante 2** | **Factor $\rho$ + Vertex Cover (algoritmo y demo):** Factor $\rho$, definición VC, algoritmo 2-aprox $O(V+E)$ y demo interactiva | 04 – 07 | 2:10 | `2:00 – 4:10` |
| **Integrante 3** | **Demostración y límites de VC:** Prueba formal $\|C\| = 2\|A\| \le 2\|C^*\|$, caso ajustado (`2.00`) y por qué falla Greedy por grado (`3.14×`) | 08 – 09 | 1:40 | `4:10 – 5:50` |
| **Integrante 4** | **TSP Métrico (algoritmo y demo):** Definición y desigualdad triangular, algoritmo MST+preorden $O(V^2)$ y demo interactiva | 10 – 12 | 2:00 | `5:50 – 7:50` |
| **Integrante 5** | **Demostración TSP + Implementación:** Prueba formal $c(H)\le 2c(H^*)$, contraejemplo no métrico (`244.7×`), caso ajustado (`1.978`), Christofides y arquitectura Python/Fuerza Bruta | 13 – 15 | 1:50 | `7:50 – 9:40` |
| **Integrante 6** | **Resultados, 4 Gráficas y Cierre:** Tablas reales (371 inst.), gráficas (Razón, Tiempo log, Escalabilidad, Casos ajustados), síntesis final y demo en vivo (`demo.py`) | 16 – 21 | 2:20 | `9:40 – 12:00` |

> **Tip de coordinación en grupo de 6:** definan una frase corta de pase entre integrantes (ej. *"Ahora [Nombre] demostrará formalmente por qué este algoritmo nunca supera el doble del óptimo"*) para no perder 10–15 s en cada cambio de turno. En los **3 minutos de preguntas**, cada integrante responde las dudas de su tramo usando el banco de la sección 3 (y el Integrante 6 o quien comparta pantalla abre el índice con la tecla `G`).

---

## 2. Guion minuto a minuto (21 diapositivas = 12:00 min)

### BLOQUE 1 — Fundamentos: P, NP y Aproximación (`0:00 – 2:30`)

- **Slide 01 · Portada (`0:00 – 0:30`, 30 s)**
  - Presentar al equipo y el problema central: cuando un problema de optimización es NP-difícil y el óptimo exacto exige tiempo exponencial, diseñamos algoritmos polinomiales con **garantía matemática $\rho \le 2$**.
  - Anticipar el alcance: demostraremos formalmente la cota 2 para **Vertex Cover** y **TSP métrico**, y mostraremos nuestra implementación propia en Python verificada en **371 instancias reales**.

- **Slide 02 · Mapa P, NP, NP-completo y NP-difícil (`0:30 – 1:20`, 50 s)**
  - Señalar el diagrama (asumiendo $P \neq NP$): **P** es lo resoluble en tiempo polinomial (destacar **MST / Prim**, pieza clave para TSP); **NP** es lo verificable en tiempo polinomial (en VC basta revisar las $E$ aristas en $O(E)$).
  - Subrayar la distinción técnica: **NP-completo** corresponde a la versión de *decisión* («¿existe cobertura de tamaño $\le k$?»), mientras que la versión de *optimización* («hallar el mínimo») es **NP-difícil**.

- **Slide 03 · Exacto vs Heurística vs Aproximación (`1:20 – 2:00`, 40 s)**
  - Contraste de 3 caminos:
    1. *Fuerza bruta:* exacta pero exponencial ($2^n$) o factorial ($(n-1)!/2$).
    2. *Heurística común:* rápida pero sin respaldo matemático en el peor caso (mencionar el adelanto: veremos un caso real donde el greedy de mayor grado falla y da `3.14×`).
    3. *Algoritmo $\rho$-aproximado:* tiempo polinomial **y** garantía formal válida para **toda** instancia.

- **Slide 04 · Factor de aproximación $\rho$ (`2:00 – 2:30`, 30 s)**
  - Mostrar $1 \le C / C^* \le \rho$ (aquí $\rho = 2$).
  - Destacar la **idea unificadora de ambas demostraciones**: como no conocemos $C^*$, acotamos nuestra solución $C$ contra una **cota inferior polinomial** ($|A| \le |C^*|$ en VC; $c(T) \le c(H^*)$ en TSP).

---

### BLOQUE 2 — Vertex Cover (`2:30 – 5:45`)

- **Slide 05 · Definición de Vertex Cover (`2:30 – 3:10`, 40 s)**
  - Leer la condición $\forall (u,v) \in E : u \in C \lor v \in C$ minimizando $|C|$.
  - Dar ejemplo concreto (monitores de red en routers para vigilar todos los enlaces). Recordar costos: verificación $O(E)$, fuerza bruta $O(2^n \cdot E)$, 2-aprox $O(V + E)$.

- **Slide 06 · Algoritmo 2-aproximado (`3:10 – 3:50`, 40 s)**
  - Explicar las 3 acciones del bucle: tomar una arista no cubierta $(u, v)$, agregar **ambos** extremos a $C$ y descartar toda arista incidente a $u$ o $v$.
  - Señalar en el código real de `vertex_cover.py` cómo el arreglo `en_cobertura[v]` evita borrar listas y logra complejidad lineal **$O(V + E)$**, registrando además el *matching* $A$.

- **Slide 07 · Demo interactiva Vertex Cover (`3:50 – 4:30`, 40 s)**
  - **Acción en pantalla:** hacer clic secuencial en los 5 botones:
    1. `Inicio` (6 nodos, 7 aristas).
    2. `1. (B,C)` → agrega B y C, apaga 5 aristas incidentes.
    3. `2. (E,F)` → única arista viva, agrega E y F.
    4. `2-Aprox (4)` → $|C| = 4$, $|A| = 2$.
    5. `Óptimo C* (3)` → $\{B, C, E\}$ cubre todo con 3 nodos → razón $4/3 = 1.333 \le 2$.

- **Slide 08 · Demostración formal $|C| \le 2|C^*|$ (`4:30 – 5:10`, 40 s)**
  - Recorrer los 4 pasos en voz clara:
    1. **Factibilidad:** termina cuando $E' = \emptyset$, luego toda arista queda cubierta.
    2. **Disjunción:** al borrar incidentes, las aristas de $A$ no comparten vértices (*matching*).
    3. **Cota inferior:** ningún vértice puede cubrir 2 aristas de $A \implies |C^*| \ge |A|$.
    4. **Cierre:** el algoritmo mete 2 vértices por arista de $A \implies |C| = 2|A| \le 2|C^*|$.

- **Slide 09 · Cota ajustada y trampa del Greedy (`5:10 – 5:45`, 35 s)**
  - Mostrar los dos pequeños grafos (*matching* $k K_2$ y estrella $K_{1,m}$): la razón es **exactamente `2.00`**, probando que la cota es ajustada.
  - Adelantarse a la pregunta clásica: *¿por qué no tomar el nodo de mayor grado?* Mostrar nuestro dato real: en el bipartito con $k=50$, greedy entrega `157` nodos ($\ge 3.14\times$), mientras la 2-aprox entrega `98` ($\le 1.96\times$).

---

### BLOQUE 3 — TSP Métrico (`5:45 – 9:05`)

- **Slide 10 · Definición de TSP Métrico (`5:45 – 6:25`, 40 s)**
  - Definir el ciclo hamiltoniano mínimo sobre grafo completo.
  - Enfatizar la **desigualdad triangular** $c(u, w) \le c(u, v) + c(v, w)$ (ej. distancias euclidianas) y el teorema de inaproximabilidad si se quita esa hipótesis.

- **Slide 11 · Algoritmo basado en MST (`6:25 – 7:05`, 40 s)**
  - Explicar las 3 etapas: raíz $r$, construir MST $T$ con **Prim $O(V^2)$** (óptimo para grafo completo) y recorrer $T$ en **preorden** cerrando en $r$.
  - Señalar en el código real de `tsp_metrico.py` que además se retorna `costo_mst` y `2 * costo_mst` para auditoría experimental.

- **Slide 12 · Demo interactiva TSP Métrico (`7:05 – 7:50`, 45 s)**
  - **Acción en pantalla:** hacer clic en los 4 botones en orden:
    1. `1. MST (13.3)` → 4 aristas mínimas que conectan los 5 puntos.
    2. `2. Doble W (26.6)` → recorrido completo ida y vuelta por el árbol ($2 \times 13.3$).
    3. `3. Preorden H (21.5)` → al saltar nodos ya visitados, el atajo `3→4` cuesta `5.3` en vez de `3.3+3.3+3.3 = 9.9`.
    4. `4. Óptimo H* (17.3)` → muestra la cadena real: $13.3 \le 17.3 \le 21.5 \le 26.6 \le 34.6$ (razón `1.24`).

- **Slide 13 · Demostración formal $c(H) \le 2 \cdot c(H^*)$ (`7:50 – 8:30`, 40 s)**
  - Recorrer la cadena central `c(H) ≤ c(W) = 2·c(T) ≤ 2·c(H*)`:
    1. Quitar una arista a $H^*$ deja un árbol de expansión $\implies c(T) \le c(H^*)$.
    2. Duplicar aristas de $T$ da un recorrido completo $W$ de costo exacto $2 \cdot c(T)$.
    3. Reemplazar subcaminos por atajos en el preorden jamás sube el costo por desigualdad triangular $\implies c(H) \le c(W) \le 2 \cdot c(H^*)$.

- **Slide 14 · Límites: no métrico, caso ajustado y Christofides (`8:30 – 9:05`, 35 s)**
  - Izquierda: si violamos la desigualdad triangular con un atajo caro $M=1000$, la razón explota a **`244.68×`**.
  - Derecha: en nuestra familia métrica ajustada, la razón sigue $2 - 2/n$, comprobada con fuerza bruta hasta $n=10$ (`1.799`) y llegando a **`1.978`** en $n=100$.
  - Mencionar brevemente **Christofides ($1.5$-aprox)** como mejora clásica.

---

### BLOQUE 4 — Implementación, Experimentos y Conclusiones (`9:05 – 12:00`)

- **Slide 15 · Implementación propia y fuerza bruta (`9:05 – 9:40`, 35 s)**
  - Presentar los módulos en Python puro (sin librerías externas) y semillas fijas para reproducibilidad total.
  - Explicar ambas fuerzas brutas: bitmasks $O(2^n \cdot E)$ hasta $n=20$ en VC (`195` grafos) y permutaciones con simetría $O((n-1)!/2)$ hasta $n=11$ en TSP (`176` instancias).

- **Slide 16 · Tablas reales (`9:40 – 10:10`, 30 s)**
  - No leer fila por fila; señalar 3 cifras:
    - En **371 instancias**, 0 violaciones de la cota 2.
    - En VC $n=20$: fuerza bruta `230 ms` vs 2-aprox `0.009 ms`.
    - En TSP $n=11$: fuerza bruta `1,484 ms` vs 2-aprox `0.039 ms` (y explicar por qué $n=12$ ya serían ~19.9M ciclos).

- **Slide 17 · Gráfica 1: Razón obtenida vs $n$ (`10:10 – 10:40`, 30 s)**
  - Señalar la línea punteada $\rho = 2.0$: ambas curvas (media y máximo observado) permanecen por debajo.
  - Comentar por qué la media en VC baja de `1.78` a `1.34–1.36` (en grafos chicos con 2–5 aristas aparecen más estrellas/matchings puros) y en TSP euclidiano se mantiene en `1.03–1.19` (máximo `1.498`).

- **Slide 18 · Gráfica 2: Tiempo vs $n$ en escala logarítmica (`10:40 – 11:05`, 25 s)**
  - Explicar el valor de la **escala logarítmica**: muestra 4 órdenes de magnitud (`24,466×` en VC y `37,635×` en TSP) y hace visible la diferencia cualitativa entre **$2^n$ (línea recta)** y **$(n-1)!/2$ (curva que se empina)**.

- **Slide 19 · Gráfica 3: Escalabilidad polinomial (`11:05 – 11:25`, 20 s)**
  - Mostrar que donde fuerza bruta es físicamente imposible, la 2-aprox resuelve **VC $n=4{,}000$ en `1.02 ms`** (lineal) y **TSP $n=1{,}000$ en `117 ms`** (cuadrática).
  - Dato brillante: en $n=1{,}000$ para TSP, $c(H)/c(T) = 1.56$ certifica sin conocer $H^*$ que el tour está dentro de $1.56\times$ del óptimo.

- **Slide 20 · Gráfica 4: Casos ajustados y garantía vs heurística (`11:25 – 11:40`, 15 s)**
  - Cerrar el arco argumental del Bloque 1: la convergencia real a `2.0` en TSP (izquierda) y cómo greedy por grado rompe `2.0` hasta `3.14×` en VC mientras la 2-aprox aguanta bajo `2.0` (derecha).

- **Slide 21 · Síntesis y conclusiones (`11:40 – 12:00`, 20 s)**
  - Recorrer los 3 pilares (rigor teórico, práctica mucho mejor que el peor caso, reproducibilidad).
  - Cerrar invitando a las preguntas y ofreciendo correr `python3 demo.py` en vivo (< 1 s) si el docente desea verlo en terminal.

---

## 3. Banco de preguntas del profesor (3 min Q&A)

1. **«¿Por qué en Vertex Cover no eligieron simplemente el vértice de mayor grado en cada paso?»**
   - *Respuesta:* Es muy intuitivo y suele andar bien en grafos aleatorios, pero **no tiene garantía constante**: en grafos bipartitos diseñados adversarialmente (como nuestra familia de Slide 9 y Slide 20), su razón crece como $\Omega(\log n)$. En nuestra prueba con $k=50$ ($n=207$), greedy dio `157` nodos ($\ge 3.14\times$ el óptimo), rompiendo la cota 2, mientras la 2-aproximación dio `98` ($\le 1.96\times$).

2. **«¿Qué pasa si las distancias del TSP no cumplen la desigualdad triangular?»**
   - *Respuesta:* Se pierde el tercer paso de la demostración ($c(H) \le c(W)$), porque un atajo directo puede costar arbitrariamente más que el camino por el árbol. De hecho, en nuestra tabla de Slide 14 (n = 4, atajo de peso $M = 1000$) la razón subió a `244.68×`. En teoría (Sahni y Gonzalez), TSP general no admite ninguna $c$-aproximación polinomial salvo que $P = NP$ (se prueba reduciendo desde Ciclo Hamiltoniano poniendo peso 1 a aristas presentes y $c \cdot n$ a ausentes).

3. **«Si para $n = 1{,}000$ no pueden calcular el óptimo $H^*$, ¿cómo saben qué tan buena es su aproximación?»**
   - *Respuesta:* Porque en el algoritmo calculamos el costo del MST $c(T)$, y ya demostramos que $c(T) \le c(H^*)$. Por tanto, la razón observable $c(H) / c(T)$ es una **cota superior certificada** de $c(H) / c(H^*)$. En $n = 1{,}000$ medimos $c(H)/c(T) = 1.564$, así que sabemos con certeza matemática que nuestro recorrido está a lo sumo a `1.564×` del óptimo.

4. **«¿Por qué en sus instancias aleatorias la razón fue ~1.1–1.4 si la cota es 2?»**
   - *Respuesta:* Porque $\rho = 2$ es una cota de **peor caso** válida para *toda* instancia. En puntos euclidianos 2D los atajos ahorran mucha distancia, bajando la media a ~1.11. Sin embargo, comprobamos con nuestros casos ajustados (Slide 9, 14 y 20) que la cota 2 **sí es alcanzable**: `2.000` exacto en VC (*matching*/estrella) y `1.978` en TSP métrico ($n=100$).

5. **«¿Por qué en TSP la fuerza bruta solo llegó hasta $n = 11$ y en Vertex Cover hasta $n = 20$?»**
   - *Respuesta:* Porque $2^{20} \approx 1.05 \times 10^6$ subconjuntos toma ~230 ms en Python, mientras que en TSP $(n-1)!/2$ crece mucho más rápido: en $n = 11$ ya son `1,814,400` ciclos (~1.48 s), y en $n = 12$ subiría a `19.9 millones` (~16 s por instancia).

6. **«¿No podrían haber calculado el óptimo exacto de TSP con programación dinámica (Held–Karp)?»**
   - *Respuesta:* Sí, Held–Karp reduce TSP exacto de $O(n!)$ a $O(n^2 2^n)$, lo que permitiría llegar a $n \approx 18\text{–}20$, aunque sigue siendo exponencial. Aquí implementamos fuerza bruta pura tal como pedía explícitamente el enunciado, justamente para contrastar el crecimiento factorial contra el polinomial.

7. **«¿Se puede bajar el factor de aproximación por debajo de 2?»**
   - *Respuesta:* Depende del problema:
     - En **TSP métrico**, sí: el algoritmo de **Christofides (1976)** logra **$\rho = 1.5$** añadiendo un *matching* perfecto de peso mínimo sobre los vértices de grado impar del MST (y en 2021 Karlin, Klein y Oveis Gharan rompieron 1.5 por una constante diminuta $10^{-36}$).
     - En **Vertex Cover**, es un problema abierto célebre: bajo la *Unique Games Conjecture* se cree que **no existe** ninguna $(2 - \epsilon)$-aproximación polinomial.

8. **«En Vertex Cover, ¿importa el orden en que escogemos las aristas?»**
   - *Respuesta:* Para garantizar $\rho \le 2$, **no importa**, porque sin importar el orden elegido, el conjunto $A$ de aristas seleccionadas siempre es un *matching* maximal y cumple $|C| = 2|A| \le 2|C^*|$. Sí puede cambiar la razón concreta de una instancia entre 1 y 2.

9. **«En TSP, ¿da igual usar Kruskal que Prim? ¿Y elegir otra raíz para el preorden?»**
   - *Respuesta:* Para la cota $\rho \le 2$ ambos sirven porque producen un MST de idéntico peso $c(T) \le c(H^*)$, y cualquier raíz garantiza $c(H) \le 2 c(T)$. Sin embargo, en complejidad computacional **Prim en $O(V^2)$** es preferible a Kruskal $O(E \log E) = O(V^2 \log V)$ porque TSP trabaja sobre un grafo completo denso ($E = \Theta(V^2)$).

10. **«¿Cuál es exactamente la diferencia entre un problema NP-completo y uno NP-difícil?»**
    - *Respuesta:* Un problema es **NP-difícil** si todo problema en NP se reduce polinomialmente a él (puede o no estar en NP; por ejemplo, problemas de optimización como minimizar $|C|$). Es **NP-completo** si además pertenece a **NP** (problemas de decisión con respuesta Sí/No verificable en tiempo polinomial).

---

## 4. Checklist técnico antes de pasar a exponer

```bash
# 1. (Opcional) Verificar la demo en vivo (< 1 segundo):
python3 demo.py

# 2. (Si el docente pide reproducir todo desde cero, ~10 segundos):
python3 experimentos.py
python3 generar_graficas.py
python3 construir_presentacion.py
```

- Abrir `index.html` (o `aproximacion_P_NP.html`) en el navegador y pulsar `F` para pantalla completa.
- Probar los botones interactivos de la **Slide 07** (Vertex Cover) y **Slide 12** (TSP Métrico) antes de iniciar.
- Si necesitan saltar a una gráfica durante las preguntas, pulsar **`G`** para abrir el índice visual.
