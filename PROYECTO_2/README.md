# 🦠 Simulación COVID — Autómatas Celulares

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-1a1a2e)
![NumPy](https://img.shields.io/badge/NumPy-2.2.6-013243?logo=numpy&logoColor=white)
![Estado](https://img.shields.io/badge/Estado-Completado-success)

Simulación interactiva de la propagación de una enfermedad infecciosa (inspirada en el COVID-19) mediante el modelo de **autómatas celulares**, desarrollada en **Python** con interfaz gráfica construida con **pygame**.

El proyecto representa a una población como una cuadrícula bidimensional en la que cada celda es un individuo. En cada paso de tiempo (día), todas las celdas actualizan su estado de forma simultánea según reglas de transición aplicadas localmente, permitiendo observar cómo evoluciona un brote epidémico y cómo distintos parámetros (contagio, vacunación, recuperación, mortalidad) modifican su curso.

---

## ✨ Características principales

- Modelo epidemiológico con **5 estados**: sano, infectado, recuperado, fallecido y vacunado.
- Reglas de transición basadas en vecindad de Moore (8 vecinos) con probabilidades configurables.
- Interfaz gráfica interactiva con **sliders** para ajustar 10 parámetros de población y epidemiológicos.
- Visualización en tiempo real de la cuadrícula, con controles de iniciar, pausar, avanzar paso a paso y reiniciar.
- Gráfico de evolución temporal con las 5 curvas de estado.
- Cálculo y visualización del **R₀ estimado** en cada día de la simulación.
- **Comparador de escenarios**: guarda hasta 3 simulaciones distintas y compara sus curvas y métricas lado a lado.
- Ventana redimensionable: la interfaz completa se reajusta dinámicamente al tamaño de la ventana.

---

## 🧬 Estados de las celdas

| Estado | Color | Descripción |
|---|---|---|
| 🟢 Sano | Verde | Individuo susceptible a contagiarse |
| 🔴 Infectado | Rojo | Portador del virus; puede contagiar a sus vecinos |
| 🔵 Recuperado | Azul | Inmune, de forma temporal o permanente según configuración |
| ⬛ Fallecido | Gris oscuro | Estado absorbente; no vuelve a cambiar |
| 🟣 Vacunado | Morado | Susceptible, pero con probabilidad de contagio reducida |

---

## 🔁 Reglas de transición

Todas las celdas se actualizan **simultáneamente** en cada paso (día), evaluando la vecindad de Moore (los 8 vecinos adyacentes):

1. **Sano → Infectado**: si tiene `n` vecinos infectados, se contagia con probabilidad `1 − (1 − p)ⁿ`, donde `p` es la probabilidad de contagio configurada.
2. **Vacunado → Infectado**: misma regla anterior, pero con la probabilidad de contagio reducida al **15 %** de su valor normal (equivalente a ~85 % de protección).
3. **Infectado → Fallecido**: cada día que permanece infectado tiene una probabilidad `death_prob` de fallecer.
4. **Infectado → Recuperado**: si sobrevive y ha permanecido infectado al menos `recovery_days` días.
5. **Recuperado → Sano**: si `immunity_days > 0`, pierde la inmunidad tras esa cantidad de días y vuelve a ser susceptible. Si `immunity_days = 0`, la inmunidad es permanente.
6. **Fallecido**: estado absorbente; la celda no vuelve a cambiar en el resto de la simulación.

### Estimación de R₀

En cada día se calcula un valor aproximado del número reproductivo básico:

```
R₀ ≈ (contagios totales / total de días-persona en estado infectado) × días para recuperarse
```

Representa el número promedio de personas que contagia un infectado durante todo su período infeccioso. Si R₀ > 1 la epidemia se sigue expandiendo; si R₀ < 1, está bajo control.

---

## ⚙️ Parámetros configurables

| Parámetro | Rango | Valor por defecto |
|---|---|---|
| Filas de la cuadrícula | 10 – 120 | 60 |
| Columnas de la cuadrícula | 10 – 120 | 60 |
| Infectados iniciales | 1 – 200 | 5 |
| Días simulados | 10 – 600 | 200 |
| Velocidad (pasos/seg) | 1 – 60 | 8 |
| Probabilidad de contagio | 0.0 – 1.0 | 0.30 |
| Días para recuperarse | 1 – 40 | 10 |
| Probabilidad de fallecimiento / día | 0.0 – 0.20 | 0.02 |
| Días de inmunidad (0 = permanente) | 0 – 90 | 20 |
| % de población vacunada | 0 % – 80 % | 20 % |

Todos los parámetros se ajustan desde la pantalla de configuración, antes de iniciar la simulación.

---

## 📚 Librerías utilizadas

| Librería | Versión | Uso en el proyecto |
|---|---|---|
| [pygame](https://www.pygame.org/) | 2.6.1 | Creación de la ventana, renderizado gráfico, manejo de eventos de mouse/teclado e interfaz interactiva |
| [numpy](https://numpy.org/) | 2.2.6 | Almacenamiento y operaciones eficientes sobre la matriz de estados de la cuadrícula |

Adicionalmente se usan módulos de la librería estándar de Python: `random` (aleatoriedad en contagios y ubicaciones), `enum` (definición de estados) y `os` / `sys` / `ctypes` (compatibilidad y escalado de resolución en Windows).

---

## 📋 Requisitos previos

- **Python 3.10 o superior** (verificar con `python --version`)
- **pip**, el gestor de paquetes de Python (se instala junto con Python)
- **Git** (opcional, solo necesario para clonar el repositorio)

---

## 🛠️ Instrucciones de instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu-usuario>/<tu-repositorio>.git
cd <tu-repositorio>

# 2. (Opcional, recomendado) Crear y activar un entorno virtual
python -m venv venv

venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux / macOS

# 3. Ingresar a la carpeta del código fuente
cd "CODIGO FUENTE"

# 4. Instalar las dependencias
pip install -r requirements.txt
```

> Alternativa rápida sin `requirements.txt`: `pip install pygame numpy`

---

## ▶️ Instrucciones de ejecución

Desde la carpeta `CODIGO FUENTE`:

```bash
python main.py
```

Se abrirá primero la **pantalla de configuración** de parámetros. Al presionar **"Iniciar Simulación"** se pasa a la pantalla principal, donde se puede correr, pausar y analizar la simulación.

---

## 📸 Capturas de pantalla de la interfaz

**Pantalla de configuración**
Permite ajustar los parámetros de población y epidemiológicos con sliders antes de correr la simulación.

![Pantalla de configuración](screenshots/pantalla_inicial.png)

**Simulación en curso**
Cuadrícula del autómata celular en tiempo real, junto al panel de control, contadores por estado y R₀ estimado.

![Simulación en curso](screenshots/simulacion_en_curso.png)

**Evolución de la epidemia**
Gráfico con la evolución temporal de las 5 curvas de estado a lo largo de toda la simulación.

![Evolución de la epidemia](screenshots/resultados_finales.png)

---

## 🎮 Controles de la interfaz

**Pestañas** (parte superior):

| Pestaña | Contenido |
|---|---|
| 🔲 Simulación | Cuadrícula del autómata + panel de control |
| 📈 Evolución | Gráfico con la evolución temporal de todos los estados |

**Panel de control:**

| Botón | Función |
|---|---|
| ▶ Iniciar | Inicia la simulación automática a la velocidad configurada |
| ⏸ Pausar | Detiene el avance automático |
| ⏭ Un Paso | Avanza manualmente un solo día |
| ↺ Reiniciar | Reinicia la simulación con los mismos parámetros |
| 💾 Guardar Escen. | Guarda el escenario actual para compararlo luego (máx. 3) |
| 📊 Comparador | Abre la pantalla de comparación de escenarios guardados |
| ⚙ Configurar | Regresa a la pantalla de configuración de parámetros |

`ESC` también regresa a la configuración en cualquier momento. La ventana admite redimensionado y maximizado; todos los elementos se reajustan automáticamente.

---

## 📊 Comparador de escenarios

Una de las funcionalidades adicionales del proyecto es guardar hasta **3 escenarios** (simulaciones ya ejecutadas con distintos parámetros) y compararlos en una misma pantalla:

- Cada escenario muestra sus parámetros clave, su R₀ estimado y el pico de infectados alcanzado.
- Se puede alternar la métrica del gráfico comparativo entre sanos, infectados, recuperados, fallecidos y vacunados.
- Es útil para analizar, por ejemplo, cómo cambia la curva de contagios al variar el porcentaje de vacunación o la probabilidad de contagio entre una corrida y otra.

---

## 🗂️ Estructura del proyecto

```
PROYECTO_2/
├── README.md
├── screenshots/
│   ├── pantalla_inicial.png
│   ├── simulacion_en_curso.png
│   └── resultados_finales.png
└── CODIGO FUENTE/
    ├── main.py                       # Punto de entrada de la aplicación
    ├── requirements.txt              # Dependencias del proyecto
    ├── DOCUMENTACION_PROYECTO_2.pdf  # Documentación técnica detallada del código
    ├── simulation/
    │   ├── states.py                 # Estados de las celdas y colores asociados
    │   └── grid.py                   # Lógica del autómata celular, reglas y cálculo de R₀
    └── gui/
        ├── colors.py                 # Paleta de colores de la interfaz
        ├── layout.py                 # Cálculo dinámico del tamaño/escala de la ventana
        ├── widgets.py                # Componentes reutilizables (Button, Slider)
        ├── config_screen.py          # Pantalla de configuración de parámetros
        ├── sim_screen.py             # Pantalla principal de simulación
        ├── chart.py                  # Gráfico de evolución epidemiológica
        └── scenario_screen.py        # Comparador de escenarios guardados
```

> 💡 `DOCUMENTACION_PROYECTO_2.pdf` explica en detalle, archivo por archivo, el funcionamiento interno del código — útil como material de apoyo para la presentación del proyecto.

---
