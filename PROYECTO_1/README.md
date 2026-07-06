# 🎲 Calculadora de Simulación

Calculadora con interfaz gráfica desarrollada en **Python (Tkinter + Matplotlib)** para
resolver los ejercicios trabajados en la materia de Simulación: generación de números
pseudoaleatorios, pruebas estadísticas de validación, generación de variables aleatorias,
autómatas celulares y modelos de simulación aplicados.

El proyecto reúne **11 módulos interactivos**, cada uno accesible desde un menú principal
en forma de tarjetas, con entrada de datos, cálculo y visualización de resultados (tablas,
texto resumen y gráficos).

---

## 📋 Descripción de los módulos incluidos

| # | Módulo | Descripción |
|---|--------|-------------|
| 1 | **Generación de Números Pseudoaleatorios** | Métodos congruencial mixto (lineal), congruencial multiplicativo y congruencial aditivo. |
| 2 | **Método de Cuadrados Medios** | Algoritmo de von Neumann: eleva la semilla al cuadrado y extrae las cifras centrales. Detecta degeneración a 0. |
| 3 | **Prueba de Promedio** | Prueba de hipótesis (Z) sobre la media de los `ri`: H0: μr = 0.5. |
| 4 | **Prueba de Varianza** | Prueba de hipótesis (Chi-cuadrada) sobre la varianza de los `ri`: H0: σ²r = 1/12. |
| 5 | **Prueba Chi-Cuadrada** | Prueba de bondad de ajuste a la distribución Uniforme(0,1), dividiendo el rango en `m` intervalos. |
| 6 | **Prueba de Uniformidad (Kolmogorov-Smirnov)** | Compara la frecuencia acumulada observada contra la teórica uniforme (estadístico D). |
| 7 | **Variable Aleatoria por Tramos** | Transformada inversa definida por tramos: `ri = RAND()` → `C = IF(ri<1/3, 8+6ri, IF(ri<2/3, 6+12ri, 12+3ri))`. |
| 8 | **Monte Carlo — Ruleta** | Simulación de ruleta americana (38 casilleros: 00, 0, 1-36), sorteo por límites acumulados y clasificación en par/impar, docena y mitad. |
| 9 | **K-Erlang y Exponencial** | Generación de variables aleatorias mediante la inversa de la distribución Gamma (`GAMMAINV`). |
| 10 | **Juego de la Vida** | Autómata celular 100% jugable, con la regla del ejercicio de clase y la regla clásica de Conway. |
| 11 | **Lotka-Volterra** | Modelo económico (analogía depredador-presa) aplicado a Bolivia: dólares disponibles vs. presión cambiaria. |

Las pantallas de pruebas estadísticas comparten un mismo cuadro de entrada, donde se puede:
- Pegar manualmente una lista de números `ri`.
- Presionar **"Usar últimos generados"** para reutilizar los números producidos en las
  pantallas de *Generación* o *Cuadrados Medios*.
- Presionar **"Cargar ejemplo de la guía"** para probar rápidamente con un conjunto de
  ejemplo visto en clase.

---

## 🖥️ Cómo se ingresan los datos y se interpretan los resultados

1. En el **menú principal** se elige el módulo a trabajar tocando su tarjeta.
2. Cada pantalla tiene sus propios campos de entrada (semillas, parámetros del generador,
   o la lista de `ri` para las pruebas) y un botón para ejecutar el cálculo.
3. Los resultados se muestran en tres formas simultáneas:
   - **Tabla** con el detalle paso a paso.
   - **Texto resumen** con la hipótesis, el estadístico, el valor crítico y los límites de
     aceptación.
   - **Gráfico** (Matplotlib embebido) que ubica visualmente el resultado dentro de la
     región de aceptación o rechazo.
4. Una etiqueta de color verde (✔) o rojo (✘) indica si se acepta o se rechaza la
   hipótesis nula H0, según corresponda al módulo.

---

## 🚀 Instrucciones de instalación y ejecución

### Requisitos previos
- Python 3.9 o superior.
- En Linux, si Tkinter no viene incluido: `sudo apt install python3-tk`

### Pasos

```bash
# 1. Clonar el repositorio
git clone <URL_DEL_REPOSITORIO>
cd PROYECTO_1

# 2. (Opcional, recomendado) Crear un entorno virtual
python -m venv venv
source venv/bin/activate      # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
cd "CODIGO FUENTE"
pip install -r requirements.txt

# 4. Ejecutar la calculadora
python main.py
```

---

## 📁 Organización del código

```
PROYECTO_1/
├── README.md
├── screenshots/                 # Capturas de pantalla de la calculadora
│   ├── PANTALLA PRINCIPAL.png
│   ├── VARIABLE ALEATORIAS PRO TRAMO.png
│   ├── MONTECARLO_RULETA.png
│   └── JUEGO DE LA VIDA.png
└── CODIGO FUENTE/
    ├── main.py                  # Punto de entrada de la aplicación
    ├── requirements.txt         # Dependencias (numpy, scipy, matplotlib)
    └── src/
        ├── calculos.py          # Toda la lógica matemática (sin interfaz)
        └── ui.py                # Interfaz gráfica (Tkinter + ttk + Matplotlib)
```

La separación entre `calculos.py` (lógica pura de cálculo) y `ui.py` (interfaz gráfica)
permite verificar las fórmulas de forma independiente de la ventana gráfica, y facilita
agregar nuevos ejercicios en el futuro.

---

## 🧮 Fórmulas aplicadas

**Cuadrados medios:** `X(i+1)` = cifras centrales de `Xi²`; `ri = Xi / 10^d`.

**Prueba de Promedio:** `Z0 = (r̄ − 0.5) · √(12n)`, comparado contra `±Z(1-α/2)` de la
normal estándar.

**Prueba de Varianza:** `V(r) = Σ(ri − r̄)² / (n−1)`, comparado contra
`LI = χ²(1-α/2, n-1) / [12(n-1)]` y `LS = χ²(α/2, n-1) / [12(n-1)]`.

**Prueba Chi-Cuadrada:** `χ²0 = Σ (Oi − Ei)² / Ei`, con `Ei = n/m`, comparado contra
`χ²(1-α, m-1)` (una cola).

**Prueba de Uniformidad (K-S):** `D = max |Fo(ri) − ri|`, comparado contra
`D_crítico = c(α) / √n`.

**Variable Aleatoria por Tramos:** transformada inversa con tres tramos de igual
probabilidad (1/3 cada uno):
```
ri < 1/3        ->  C = 8  + 6·ri     (tramo [8, 10))
1/3 ≤ ri < 2/3  ->  C = 6  + 12·ri    (tramo [10, 14))
ri ≥ 2/3        ->  C = 12 + 3·ri     (tramo [14, 15])
```

**Monte Carlo — Ruleta:** 38 casilleros (00, 0, 1-36), cada uno con probabilidad `1/38`.
Cada tirada genera `r = RAND()` y se ubica en el intervalo acumulado correspondiente,
clasificándose en par/impar, docena (1ª/2ª/3ª) y mitad (1-18 / 19-36).

**K-Erlang y Exponencial:** generación por transformada inversa de la distribución Gamma
(`GAMMAINV`), con la Exponencial como caso particular de forma = 1.

**Juego de la Vida:** autómata celular sobre entorno de Moore (8 vecinas), con la regla
del ejercicio de clase (una célula viva permanece viva; una célula muerta se activa con
1 o 2 vecinas vivas) y, como modo alternativo, la regla clásica de Conway.

**Lotka-Volterra (Bolivia):** sistema de ecuaciones diferenciales
`dx/dt = αx − βxy`, `dy/dt = δxy − γy`, resuelto numéricamente, donde `x` representa la
disponibilidad de dólares y `y` la presión cambiaria.

---

## 🛠️ Librerías y herramientas utilizadas

- **Tkinter / ttk** — interfaz gráfica nativa de Python.
- **Matplotlib** — gráficos embebidos en la interfaz.
- **NumPy** — cálculo numérico.
- **SciPy** — funciones estadísticas (`scipy.stats.norm`, `scipy.stats.chi2`,
  `scipy.stats.gamma`) e integración de ecuaciones diferenciales (`scipy.integrate.odeint`).

---

## 📸 Capturas de pantalla

**Pantalla principal — menú de módulos**

![Pantalla principal](screenshots/PANTALLA%20PRINCIPAL.png)

**Variable aleatoria por tramos**

![Variable aleatoria por tramos](screenshots/VARIABLE%20ALEATORIAS%20PRO%20TRAMO.png)

**Monte Carlo — Ruleta**

![Monte Carlo - Ruleta](screenshots/MONTECARLO_RULETA.png)

**Juego de la Vida**

![Juego de la Vida](screenshots/JUEGO%20DE%20LA%20VIDA.png)

---
