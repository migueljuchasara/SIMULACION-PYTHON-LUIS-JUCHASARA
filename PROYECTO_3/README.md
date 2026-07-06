# 🌾 Planta Procesadora de Quinua — El Grano Que Te Falta

**Simulación interactiva del modelo Lotka-Volterra aplicada a una planta procesadora de quinua.**

Un silo animado, un medidor tipo velocímetro y un engranaje giratorio muestran en tiempo real cómo el **stock de quinua disponible** y el **nivel de procesamiento de la planta** se afectan mutuamente. La simulación incluye eventos aleatorios (sequías, fallas de maquinaria, mejoras tecnológicas) y dos acciones que el jugador puede activar para intentar mantener la planta estable el mayor tiempo posible.

Proyecto académico desarrollado en **Python**, con **Tkinter** (interfaz gráfica) y **Matplotlib** (gráficos en tiempo real).

---

## 📑 Tabla de contenido

1. [Capturas de pantalla](#-capturas-de-pantalla)
2. [Explicación del modelo](#-explicación-del-modelo)
3. [Variables y parámetros](#-variables-y-parámetros)
4. [Librerías utilizadas](#-librerías-utilizadas)
5. [Instrucciones de instalación](#️-instrucciones-de-instalación)
6. [Instrucciones de ejecución](#️-instrucciones-de-ejecución)
7. [Ejemplo de simulación con resultados](#-ejemplo-de-simulación-con-resultados)
8. [Estructura del proyecto](#-estructura-del-proyecto)
9. [Cómo subir este proyecto a GitHub](#️-cómo-subir-este-proyecto-a-github)
10. [Sobre el proyecto](#-sobre-el-proyecto)

---

## 📸 Capturas de pantalla

| Pantalla inicial | Simulación en curso | Resultados finales |
|---|---|---|
| ![Pantalla inicial](capturas/01_pantalla_inicio.png) | ![Simulación en curso](capturas/02_simulacion_en_curso.png) | ![Resultados finales](capturas/03_resultados_finales.png) |

Las tres imágenes están en la carpeta [`capturas/`](capturas/) en la raíz del repositorio:

- **Pantalla inicial**: ventana recién abierta, con los parámetros por defecto (x₀ = 10 000 kg, y₀ = 2 000 kg/día) sin iniciar la simulación.
- **Simulación en curso**: día 15 de 180, con el silo bajando, el medidor de procesamiento subiendo, la barra de salud de la planta en 79 % y el gráfico mostrando el cruce característico entre stock y procesamiento.
- **Resultados finales**: pestaña "📊 Resultados" al finalizar los 180 días, con la tabla numérica día a día, el registro de eventos (mantenimiento exitoso, mejora tecnológica) y el resumen final marcando ✅ ÉXITO.

---

## 🧠 Explicación del modelo

El modelo Lotka-Volterra describe clásicamente la relación entre presas y depredadores. En este proyecto se usa como **analogía industrial** para una planta procesadora de quinua:

| Modelo clásico | Planta procesadora de quinua |
|---|---|
| Presas | Stock de quinua en almacén |
| Depredadores | Nivel de procesamiento de la planta |
| Crecimiento de presas | Llegada de quinua de productores |
| Depredación | Consumo de quinua por la planta |
| Aumento de depredadores | Mayor procesamiento cuando hay suficiente stock |
| Muerte de depredadores | Reducción por mantenimiento, costos, fallas o baja demanda |

**Idea central:** si hay más quinua disponible, la planta puede procesar más; pero si la planta procesa demasiado, el stock de quinua disminuye.

### Ecuaciones

```
dx/dt = α x − β x y
dy/dt = δ x y − γ y
```

Donde `x(t)` es el stock de quinua disponible (kg) y `y(t)` es el nivel de procesamiento de la planta (kg/día).

El sistema se resuelve numéricamente con el método **Runge-Kutta de 4º orden (RK4)**, mucho más estable que Euler simple para este tipo de ecuaciones diferenciales acopladas.

> **Nota:** en el modelo clásico, la llegada de quinua es proporcional al stock actual (igual que la reproducción de presas). Es una simplificación que se conserva para respetar fielmente las ecuaciones clásicas solicitadas en el proyecto, aunque en una planta real la llegada de materia prima suele depender más de la producción agrícola externa que del stock ya almacenado. Este punto puede mencionarse como reflexión durante la presentación.

Como capa adicional (no modifica las ecuaciones, solo limita valores extremos), el silo y la planta tienen una **capacidad máxima física**: si el stock supera la capacidad del silo, el excedente se considera vendido/exportado; si el procesamiento supera la capacidad de la planta, se satura en su máximo. Esto evita valores irreales y agrega una restricción realista de infraestructura.

---

## 📊 Variables y parámetros

| Símbolo | Nombre en la interfaz | Significado | Valor de ejemplo |
|---|---|---|---|
| `x(0)` | Stock inicial de quinua | Quinua disponible al inicio (kg) | 10 000 kg |
| `y(0)` | Procesamiento inicial | Nivel de procesamiento al inicio (kg/día) | 2 000 kg/día |
| `α` (alpha) | Tasa de llegada de quinua | Qué tan rápido llega quinua de los productores | 0.042 |
| `β` (beta) | Tasa de consumo por procesamiento | Qué tanta quinua consume la planta al procesar | 0.00003 |
| `δ` (delta) | Conversión de stock en producción | Qué tan bien la planta convierte stock disponible en procesamiento activo | 0.000005 |
| `γ` (gamma) | Reducción por mantenimiento/fallas | Qué tan rápido baja el procesamiento por costos, fallas o baja demanda | 0.035 |
| `T` | Tiempo total de simulación | Duración total de la simulación, en días | 180 días |
| `dt` | Paso de tiempo | Tamaño del paso de integración numérica (RK4), en días | 0.5 días |

Todos estos valores son **editables desde la interfaz** antes de iniciar la simulación.

### 🎲 Eventos aleatorios del juego

Durante la simulación pueden ocurrir eventos temporales que modifican los parámetros por unos días:

| Evento | Tipo | Efecto | Duración |
|---|---|---|---|
| Sequía en la región | 🔴 Malo | Baja la llegada de quinua (α × 0.5) | 10 días |
| Cosecha abundante | 🟢 Bueno | Sube la llegada de quinua (α × 1.6) | 8 días |
| Alta demanda del mercado | 🟡 Neutro | Sube el consumo por procesamiento (β × 1.4) | 8 días |
| Falla de maquinaria | 🔴 Malo | Aumenta el desgaste del procesamiento (γ × 1.8) | 6 días |
| Mantenimiento exitoso | 🟢 Bueno | Reduce el desgaste (γ × 0.6) | 8 días |
| Mejora tecnológica | 🟢 Bueno | Sube la conversión de stock en producción (δ × 1.5) | 10 días |
| Corte de energía | 🔴 Malo | Reduce la capacidad de procesamiento (δ × 0.4) | 5 días |

### 🎮 Acciones del jugador

- 🌾 **Comprar quinua extra**: aumenta el stock de golpe (compra a otro proveedor). Tiempo de espera: 15 días simulados.
- 🔧 **Mantenimiento preventivo**: reduce temporalmente el desgaste del procesamiento (γ). Tiempo de espera: 20 días simulados.

### 🏁 Condiciones de fin de partida

- 🏆 **Éxito**: la planta se mantiene operando (sin llegar a 0) durante todo el tiempo total de simulación.
- 💥 **Colapso**: el stock o el procesamiento llegan a cero antes de tiempo.

---

## 💻 Librerías utilizadas

| Librería | Uso | ¿Requiere instalación? |
|---|---|---|
| **Python 3.10+** | Lenguaje base del proyecto | Se instala aparte |
| **Tkinter** | Interfaz gráfica (ventanas, pestañas, botones, canvas) | Incluida en Python (ver nota Linux más abajo) |
| **Matplotlib** | Gráficos en tiempo real embebidos en la interfaz | Sí → `requirements.txt` |
| **NumPy** | Cálculos numéricos usados por los gráficos | Se instala automáticamente junto con Matplotlib |
| `math`, `csv`, `json`, `random`, `datetime` | Módulos estándar de Python | No, vienen incluidos con Python |

---

## ⚙️ Instrucciones de instalación

### 1. Requisitos previos

Tener instalado **Python 3.10 o superior**. Se puede verificar con:

```bash
python --version
```

### 2. Clonar o descargar el repositorio

```bash
git clone https://github.com/TU-USUARIO/quinua-lotka-volterra-juego.git
cd quinua-lotka-volterra-juego
```

### 3. (Opcional pero recomendado) Crear un entorno virtual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac / Linux
source .venv/bin/activate
```

### 4. Instalar las dependencias

Las dependencias están dentro de la carpeta `CODIGO FUENTE COMPLETO/`:

```bash
pip install -r "CODIGO FUENTE COMPLETO/requirements.txt"
```

### 5. Tkinter en Linux

En Windows y Mac, Tkinter viene incluido con Python. En **Linux (Ubuntu/Debian)**, si al ejecutar aparece un error de `tkinter`, instalarlo con:

```bash
sudo apt-get install python3-tk
```

---

## ▶️ Instrucciones de ejecución

Todo el código fuente vive dentro de la carpeta `CODIGO FUENTE COMPLETO/`, así que hay que entrar en ella antes de ejecutar:

```bash
cd "CODIGO FUENTE COMPLETO"
python main.py
```

Se abrirá la ventana del juego. Desde ahí:

1. Ajustar los parámetros del modelo en el panel izquierdo (o dejar los valores por defecto).
2. Presionar **▶ Iniciar simulación**.
3. Observar el silo, el medidor de procesamiento y el gráfico en tiempo real en la pestaña **🎮 Juego**.
4. Usar las acciones del jugador si la planta empieza a perder estabilidad.
5. Revisar la tabla numérica y el resumen final en la pestaña **📊 Resultados**, y exportarlos a CSV si se desea.
6. Presionar **⟲ Reiniciar** para probar otros parámetros.

---

## 📈 Ejemplo de simulación con resultados

Ejecutando la simulación con los valores por defecto (x₀ = 10 000 kg, y₀ = 2 000 kg/día, α = 0.042, β = 0.00003, δ = 0.000005, γ = 0.035, T = 180 días, dt = 0.5) se obtiene, entre otros, el siguiente resumen:

| Indicador | Valor |
|---|---|
| Días simulados | 180 |
| Stock final | 11 138.4 kg |
| Procesamiento final | 1 890.2 kg/día |
| Stock máximo / mínimo | 12 188.4 kg / 3 846.9 kg |
| Procesamiento máximo / mínimo | 2 214.6 kg/día / 818.3 kg/día |
| Eventos aleatorios ocurridos | 5 |
| Resultado | ✅ Sin colapso |

El detalle día a día de esta corrida está disponible en [`CODIGO FUENTE COMPLETO/ejemplos/resultado_ejemplo_simulacion.csv`](CODIGO%20FUENTE%20COMPLETO/ejemplos/resultado_ejemplo_simulacion.csv), generado con una semilla fija para que sea reproducible.

**Interpretación:** el stock y el procesamiento oscilan de forma acoplada, tal como predice el modelo Lotka-Volterra: cuando el stock sube, el procesamiento reacciona subiendo poco después; cuando el procesamiento consume demasiado stock, este cae, lo que eventualmente obliga al procesamiento a bajar también. Esta dinámica cíclica responde a la pregunta central del proyecto: la relación entre stock y capacidad de procesamiento genera un **equilibrio dinámico, no estático**, y una planta real debe planificar considerando estos ciclos de abundancia y escasez.

---

## 📁 Estructura del proyecto

```
PROYECTO_3/
├── README.md                                 # Este archivo
└── CODIGO FUENTE COMPLETO/                   # Todo el código fuente del proyecto
    ├── main.py                               # Punto de entrada
    ├── simulacion.py                         # Modelo Lotka-Volterra (RK4) + eventos + puntaje
    ├── interfaz.py                           # Interfaz gráfica (Tkinter + Matplotlib)
    ├── requirements.txt                      # Dependencias
    ├── LICENSE                               # Licencia de uso del proyecto
    ├── .gitignore                            # Archivos/carpetas que Git debe ignorar
    └── ejemplos/
        └── resultado_ejemplo_simulacion.csv  # Ejemplo de simulación completa
```

> Para una explicación detallada de qué hace cada archivo (definiciones, clases, métodos y su relación entre sí), ver el documento **`Documentacion_Codigo_Fuente_Quinua_Dynamics.docx`** incluido en el repositorio.

---

## ☁️ Cómo subir este proyecto a GitHub

Este proyecto ya incluye un repositorio Git local inicializado con un primer commit. Para subirlo a tu cuenta de GitHub:

1. Crear un repositorio nuevo y vacío en GitHub (sin README, sin licencia, para no generar conflictos), por ejemplo llamado `quinua-lotka-volterra-juego`.
2. En la carpeta del proyecto, conectar el repositorio remoto y subir el contenido:

```bash
git remote add origin https://github.com/TU-USUARIO/quinua-lotka-volterra-juego.git
git branch -M main
git push -u origin main
```

3. Reemplazar `TU-USUARIO` por tu usuario real de GitHub.

---

## 🎓 Sobre el proyecto

Desarrollado como proyecto académico: *Simulación Lotka-Volterra aplicada a una Planta Procesadora de Quinua* — aplicación correcta del modelo clásico depredador-presa a un caso industrial, con interfaz gráfica, parámetros editables, resultados gráficos y numéricos, y una capa de juego (eventos, acciones y puntaje) para facilitar la comprensión del comportamiento dinámico del sistema.

**¿Cómo afecta la relación entre el stock de quinua y la capacidad de procesamiento al funcionamiento de una planta industrial?**
Este proyecto responde a esa pregunta mostrando, en tiempo real y de forma interactiva, cómo ambas variables se regulan mutuamente en ciclos de abundancia y escasez, y cómo decisiones puntuales (comprar quinua extra, hacer mantenimiento preventivo) pueden ayudar a mantener la estabilidad del sistema frente a eventos externos impredecibles.
