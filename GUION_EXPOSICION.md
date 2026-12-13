# Guion Simple de Exposición (6 integrantes · 12 min + 3 min preguntas)

**Presentación:** `index.html` / `aproximacion_P_NP.html` (**16 diapositivas**, directas al grano).  
**Teclas útiles:** `←` / `→` o `Espacio` para avanzar · `F` pantalla completa · `G` índice de láminas · `N` ver/ocultar notas rápidas.

---

## 1. Reparto para los 6 integrantes (~2:00 min cada uno)

| Integrante | Diapositivas | Tiempo | Qué le toca explicar (en simple) |
| :--- | :---: | :---: | :--- |
| **Integrante 1** | 01 – 03 | 2:00 | Portada · qué es P, NP y NP-completo · por qué aproximar y qué significa razón $\le 2$ |
| **Integrante 2** | 04 – 06 | 2:00 | **Vertex Cover:** qué busca el problema · cómo funciona el algoritmo 2-aprox · **demo con botones** |
| **Integrante 3** | 07 – 08 | 1:50 | **Demostración Vertex Cover** (3 pasos simples) + cómo funciona nuestra fuerza bruta de VC |
| **Integrante 4** | 09 – 11 | 2:00 | **TSP Métrico:** qué busca + desigualdad triangular · algoritmo MST+preorden · **demo con botones** |
| **Integrante 5** | 12 – 13 | 1:50 | **Demostración TSP** (3 pasos simples) + cómo funciona nuestra fuerza bruta de TSP |
| **Integrante 6** | 14 – 16 | 2:20 | **Gráfica 1 (Razón vs $n$)** + **Gráfica 2 (Tiempo vs $n$)** + conclusiones (y `python3 demo.py` si piden) |

---

## 2. Qué decir en cada diapositiva (lenguaje natural)

### Integrante 1 — Fundamentos (`0:00 – 2:00`)
- **Slide 01 (0:30):** Saludar y presentar el tema: vamos a ver cómo resolver rápido dos problemas difíciles (Vertex Cover y TSP métrico) garantizando que nuestra respuesta nunca cueste más del doble que la óptima.
- **Slide 02 (0:45):** Explicar en simple las 3 clases:
  - **P:** se resuelve rápido (tiempo polinomial), como ordenar o hallar un MST.
  - **NP:** si nos dan una respuesta, podemos revisar rápido si es válida.
  - **NP-completo:** son los más difíciles de NP; no tienen algoritmo rápido conocido para el óptimo exacto (ahí entran Vertex Cover y TSP).
- **Slide 03 (0:45):** Si usamos **fuerza bruta** hallamos el óptimo, pero el tiempo crece como $2^n$ o $(n-1)!$ y se vuelve imposible. Por eso usamos un **algoritmo 2-aproximado**: corre rápido y garantiza matemáticamente que `aproximación / óptimo ≤ 2`. *(Dar pase al Integrante 2).*

### Integrante 2 — Vertex Cover: problema y algoritmo (`2:00 – 4:00`)
- **Slide 04 (0:35):** Explicar **Vertex Cover**: dado un grafo, elegir la menor cantidad de nodos para que todas las aristas queden tocadas (ejemplo fácil: poner cámaras en cruces de pasillos para vigilar todos los pasillos).
- **Slide 05 (0:40):** Explicar la **2-aproximación** (3 pasos): agarro una arista cualquiera `(u, v)`, meto a **los dos** extremos en mi respuesta y borro todas las aristas que tocan a `u` o a `v`; repito hasta que no queden aristas. Mostrar en el código de Python que con un arreglo `cubierto[]` se hace en una sola pasada: **$O(V + E)$**.
- **Slide 06 (0:45):** Hacer clic en los 5 botones de la demo:
  1. `Inicio` → grafo de 6 nodos y 7 aristas.
  2. `1. (B,C)` → metemos B y C y se eliminan las 6 aristas incidentes a B o C.
  3. `2. (E,F)` → solo queda `(E, F)`, metemos E y F.
  4. `2-Aprox (4)` → nos dio 4 nodos.
  5. `Óptimo (3)` → el mejor posible era `{B, C, E}` (3 nodos). Razón `4/3 = 1.33 ≤ 2`. *(Dar pase al Integrante 3).*

### Integrante 3 — Demostración y fuerza bruta de Vertex Cover (`4:00 – 5:50`)
- **Slide 07 (1:00):** Explicar la prueba en **3 frases** (esta parte siempre la valoran mucho):
  1. Llamemos `A` a las aristas que eligió el algoritmo. Como en cada paso borramos las que tocaban sus extremos, **las aristas de A no comparten ningún nodo entre sí**.
  2. La solución óptima `C*` tiene que cubrir todas esas aristas. Como no se tocan, un mismo nodo no puede cubrir dos aristas de `A`, así que **`C*` necesita al menos 1 nodo por cada arista de `A`** (`|C*| ≥ |A|`).
  3. Nuestro algoritmo agrega exactamente **2 nodos** por cada arista de `A`. Por eso `|C| = 2|A| ≤ 2|C*|`. Nunca pasa del doble.
- **Slide 08 (0:50):** Para medir la razón real en instancias pequeñas, implementamos **fuerza bruta** en 6 líneas con `itertools.combinations`: probamos subconjuntos de tamaño 0, 1, 2… y el primero que cubra todas las aristas es el óptimo. Peor caso $O(2^n \cdot E)$: en $n=18$ ya tarda `235 ms` vs `0.0075 ms` de la 2-aprox. *(Dar pase al Integrante 4).*

### Integrante 4 — TSP Métrico: problema y algoritmo (`5:50 – 7:50`)
- **Slide 09 (0:40):** Explicar **TSP**: visitar todas las ciudades una sola vez y volver al inicio con el menor recorrido total. Explicar **métrico** (desigualdad triangular): *"ir directo de una ciudad a otra nunca es más largo que pasar por una tercera ciudad"*. En mapas 2D (distancia euclidiana) siempre se cumple.
- **Slide 10 (0:40):** Explicar el **algoritmo MST + Preorden** en 3 pasos:
  1. Elegimos una ciudad raíz.
  2. Construimos el **Árbol de Expansión Mínima (MST)** con **Prim** ($O(V^2)$).
  3. Recorremos ese árbol en **preorden (DFS)** anotando cada ciudad la primera vez que la visitamos y al final volvemos al inicio. Complejidad total: **$O(V^2)$**.
- **Slide 11 (0:40):** Hacer clic en los 4 botones de la demo:
  1. `1. MST (13.3)` → árbol mínimo que une las 5 ciudades.
  2. `2. Ida/Vuelta (26.6)` → si caminamos ida y vuelta por el árbol pagamos el doble.
  3. `3. Preorden (21.5)` → al saltar ciudades ya visitadas tomamos atajos (`3→4` y `5→1`) y el costo baja.
  4. `4. Óptimo (17.3)` → el mejor recorrido cuesta `17.3`; nuestra razón es `21.5 / 17.3 = 1.24 ≤ 2`. *(Dar pase al Integrante 5).*

### Integrante 5 — Demostración y fuerza bruta de TSP (`7:50 – 9:40`)
- **Slide 12 (1:00):** Explicar la prueba en **3 frases** apoyándose en la fórmula `c(H) ≤ c(W) = 2·c(T) ≤ 2·c(H*)`:
  1. Si al ciclo óptimo `H*` le quitamos una arista, queda un árbol que conecta todas las ciudades. Como el MST `T` es el árbol más barato posible, **`c(T) ≤ c(H*)`**.
  2. Si recorremos el árbol `T` de ida y vuelta (recorrido `W`), pasamos dos veces por cada arista, así que **`c(W) = 2 · c(T)`**.
  3. Al convertir `W` en nuestro tour en preorden `H`, saltamos ciudades repetidas usando atajos directos. Por la **desigualdad triangular**, esos atajos nunca aumentan el costo: **`c(H) ≤ c(W) = 2·c(T) ≤ 2·c(H*)`**.
- **Slide 13 (0:50):** Para comparar contra el óptimo real, la **fuerza bruta** fija la ciudad `0` y prueba las `(n - 1)!` permutaciones con `itertools.permutations`. En $n = 10$ ya evalúa `362,880` recorridos (`649 ms`) frente a `0.035 ms` de la 2-aprox. *(Dar pase al Integrante 6).*

### Integrante 6 — Resultados, gráficas y cierre (`9:40 – 12:00`)
- **Slide 14 (0:50):** Mostrar la **Gráfica 1 (Razón vs $n$)**. Probamos **286 instancias reales** en Python (151 grafos en VC y 135 mapas euclidianos en TSP). Señalar la línea punteada en **`2.0`**: en **ninguna instancia** se pasó de 2. Incluso el promedio quedó bastante debajo (`1.39–1.77` en VC y `1.04–1.19` en TSP).
- **Slide 15 (0:45):** Mostrar la **Gráfica 2 (Tiempo vs $n$)**. El contraste visual es inmediato: la curva naranja de fuerza bruta se dispara hacia arriba al crecer $n$ (`235 ms` en VC $n=18$ y `649 ms` en TSP $n=10$), mientras la 2-aproximación (azul) se mantiene casi en `0 ms` (decenas de miles de veces más rápida).
- **Slide 16 (0:45):** Leer la tabla resumen y las 3 conclusiones (garantía demostrada $\le 2$, salto enorme en velocidad y desempeño práctico mejor que el peor caso). Agradecer e invitar a preguntas.

---

## 3. Las 6 preguntas más probables (respuestas cortas y fáciles)

1. **«¿Por qué la razón en sus pruebas dio ~1.1 o ~1.4 y no 2?»**  
   *Respuesta:* Porque 2 es el **límite máximo de peor caso**. En instancias aleatorias normales el resultado suele ser mucho mejor que el doble, pero la garantía asegura que *nunca* se pasará de 2.

2. **«¿Puede llegar exactamente a 2 en algún grafo de Vertex Cover?»**  
   *Respuesta:* Sí. Por ejemplo, en un grafo estrella (1 nodo al centro unido a varios nodos alrededor), el óptimo es `1` (solo el centro), pero la 2-aprox toma una arista y mete `2` nodos → razón exacta `2 / 1 = 2.0`.

3. **«¿Por qué en TSP hace falta que se cumpla la desigualdad triangular?»**  
   *Respuesta:* Porque en el paso 3 de la demostración asumimos que tomar un atajo directo (`u → w`) cuesta igual o menos que dar el rodeo por el árbol (`u → v → w`). Sin esa propiedad, un atajo podría ser carísimo y romper la cota de 2.

4. **«¿Por qué en Vertex Cover llegaron a $n = 18$ y en TSP solo a $n = 10$?»**  
   *Respuesta:* Porque en TSP la fuerza bruta crece como factorial `(n - 1)!`, mucho más rápido que `2^n`. En $n = 10$ ya son `362,880` recorridos (~0.65 s); con $n = 11$ subiría a `3.6 millones` (~7 s por instancia).

5. **«¿Importa qué arista elegimos en cada paso de Vertex Cover?»**  
   *Respuesta:* Para garantizar que la razón no pase de 2, **no importa**: elijas el orden que elijas, las aristas elegidas nunca comparten nodos y la prueba `|C| = 2|A| ≤ 2|C*|` siempre se cumple.

6. **«¿Da igual usar Prim o Kruskal para el MST del TSP?»**  
   *Respuesta:* Para la cota de 2 sí, porque ambos encuentran un MST del mismo peso mínimo. Usamos Prim porque en un grafo completo con matriz de distancias corre directo en $O(V^2)$.
