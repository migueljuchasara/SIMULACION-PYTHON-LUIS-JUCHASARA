"""
simulacion.py
-------------
Motor matemático del juego "Quinua Dynamics".

Aplica el modelo clásico de Lotka-Volterra (depredador-presa) como analogía
de una planta procesadora de quinua:

    x(t) = stock de quinua disponible en almacén (kg)
    y(t) = nivel de procesamiento de la planta (kg/día)

    dx/dt = alpha*x - beta*x*y
    dy/dt = delta*x*y - gamma*y

Donde:
    alpha  -> tasa de llegada/reposición de quinua
    beta   -> tasa de consumo de quinua por procesamiento
    delta  -> capacidad de convertir stock disponible en producción activa
    gamma  -> reducción del procesamiento por mantenimiento, costos o fallas

El sistema se resuelve con el método Runge-Kutta de 4to orden (RK4), que es
mucho más estable que Euler simple para este tipo de ecuaciones.

Nota pedagógica: en el modelo clásico, la "llegada de quinua" es proporcional
al stock actual (igual que la reproducción de presas). Es una simplificación
que se conserva para respetar fielmente las ecuaciones clásicas solicitadas
en las instrucciones del proyecto, aunque en una planta real la llegada de
materia prima suele ser más constante. Esto se puede mencionar como punto de
análisis en la presentación.
"""

import random


class EventoAleatorio:
    """Representa un evento temporal que modifica los parámetros del modelo
    (ej. sequía, falla de maquinaria, mejora tecnológica)."""

    def __init__(self, nombre, descripcion, duracion_dias, tipo="neutro",
                 factor_alpha=1.0, factor_beta=1.0, factor_delta=1.0, factor_gamma=1.0):
        self.nombre = nombre
        self.descripcion = descripcion
        self.duracion_dias = duracion_dias
        self.dias_restantes = duracion_dias
        self.tipo = tipo  # "bueno", "malo" o "neutro" (para colores en la interfaz)
        self.factor_alpha = factor_alpha
        self.factor_beta = factor_beta
        self.factor_delta = factor_delta
        self.factor_gamma = factor_gamma

    def copia(self):
        return EventoAleatorio(self.nombre, self.descripcion, self.duracion_dias,
                                self.tipo, self.factor_alpha, self.factor_beta,
                                self.factor_delta, self.factor_gamma)


# Catálogo de eventos posibles. Cada uno afecta uno de los 4 parámetros
# del modelo durante un número de días, simulando situaciones reales de
# una planta procesadora de quinua.
CATALOGO_EVENTOS = [
    EventoAleatorio("Sequía en la región", "Baja la llegada de quinua de los productores.",
                     duracion_dias=10, tipo="malo", factor_alpha=0.5),
    EventoAleatorio("Cosecha abundante", "Aumenta la llegada de quinua al almacén.",
                     duracion_dias=8, tipo="bueno", factor_alpha=1.6),
    EventoAleatorio("Alta demanda del mercado", "Sube el consumo de quinua por procesamiento.",
                     duracion_dias=8, tipo="neutro", factor_beta=1.4),
    EventoAleatorio("Falla de maquinaria", "Aumenta el desgaste del procesamiento.",
                     duracion_dias=6, tipo="malo", factor_gamma=1.8),
    EventoAleatorio("Mantenimiento exitoso", "Reduce el desgaste del procesamiento.",
                     duracion_dias=8, tipo="bueno", factor_gamma=0.6),
    EventoAleatorio("Mejora tecnológica", "Sube la capacidad de convertir stock en producción.",
                     duracion_dias=10, tipo="bueno", factor_delta=1.5),
    EventoAleatorio("Corte de energía", "Reduce temporalmente la capacidad de procesamiento.",
                     duracion_dias=5, tipo="malo", factor_delta=0.4),
]


class SimulacionQuinua:
    """Encapsula el estado y la evolución del sistema Lotka-Volterra aplicado
    a la planta procesadora de quinua."""

    def __init__(self, x0, y0, alpha, beta, delta, gamma, dt,
                 capacidad_silo=None, capacidad_planta=None,
                 prob_evento_diaria=0.05, semilla=None):
        self.x0 = x0
        self.y0 = y0
        self.alpha0 = alpha
        self.beta0 = beta
        self.delta0 = delta
        self.gamma0 = gamma
        self.dt = dt
        # Capacidad física del silo y de la planta (limita valores extremos,
        # simulando restricciones reales de infraestructura).
        self.capacidad_silo = capacidad_silo if capacidad_silo else x0 * 2.5
        self.capacidad_planta = capacidad_planta if capacidad_planta else y0 * 3.5
        self.prob_evento_diaria = prob_evento_diaria
        self.rng = random.Random(semilla)
        self.reiniciar()

    def reiniciar(self):
        self.t = 0.0
        self.x = self.x0
        self.y = self.y0
        self.historial = []          # historial completo (resolución fina, para exportar)
        self.eventos_activos = []
        self.log_eventos = []
        self.puntaje = 0.0
        self.num_eventos = 0
        self.colapsado = False
        self.causa_colapso = ""
        self._registrar(evento=None, nota="")

    # ------------------------------------------------------------------
    # Núcleo matemático
    # ------------------------------------------------------------------
    def _parametros_efectivos(self):
        """Aplica los multiplicadores de los eventos activos sobre los
        parámetros base del modelo."""
        a, b, d, g = self.alpha0, self.beta0, self.delta0, self.gamma0
        for ev in self.eventos_activos:
            a *= ev.factor_alpha
            b *= ev.factor_beta
            d *= ev.factor_delta
            g *= ev.factor_gamma
        return a, b, d, g

    @staticmethod
    def _derivadas(x, y, a, b, d, g):
        dxdt = a * x - b * x * y
        dydt = d * x * y - g * y
        return dxdt, dydt

    def paso(self):
        """Avanza un paso de tiempo dt usando Runge-Kutta de 4to orden.
        Devuelve (colapso: bool, evento_nuevo: EventoAleatorio|None)."""
        if self.colapsado:
            return True, None

        dt = self.dt
        a, b, d, g = self._parametros_efectivos()

        def f(x, y):
            return self._derivadas(x, y, a, b, d, g)

        x, y = self.x, self.y
        k1x, k1y = f(x, y)
        k2x, k2y = f(x + dt / 2 * k1x, y + dt / 2 * k1y)
        k3x, k3y = f(x + dt / 2 * k2x, y + dt / 2 * k2y)
        k4x, k4y = f(x + dt * k3x, y + dt * k3y)

        x_nuevo = x + dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        y_nuevo = y + dt / 6 * (k1y + 2 * k2y + 2 * k3y + k4y)

        colapso = False
        causa = ""
        if x_nuevo <= 0:
            x_nuevo = 0.0
            colapso = True
            causa = "El stock de quinua llegó a cero: la planta se quedó sin materia prima."
        if y_nuevo <= 0:
            y_nuevo = 0.0
            if colapso:
                causa = "El stock y el procesamiento llegaron a cero al mismo tiempo."
            else:
                causa = "El nivel de procesamiento llegó a cero: la planta dejó de operar."
            colapso = True

        # Restricciones físicas de capacidad (silo y planta no son infinitos)
        nota = ""
        if x_nuevo > self.capacidad_silo:
            x_nuevo = self.capacidad_silo
            nota = "Silo lleno: excedente exportado/vendido."
        if y_nuevo > self.capacidad_planta:
            y_nuevo = self.capacidad_planta
            nota = (nota + " " if nota else "") + "Capacidad máxima de la planta alcanzada."

        self.x, self.y = x_nuevo, y_nuevo
        self.t += dt

        # Puntaje: se acumula mientras el sistema se mantiene saludable
        salud = self.salud_sistema()
        self.puntaje += salud * dt * 10

        # Actualizar duración de eventos activos
        terminados = []
        for ev in self.eventos_activos:
            ev.dias_restantes -= dt
            if ev.dias_restantes <= 0:
                terminados.append(ev)
        for ev in terminados:
            self.eventos_activos.remove(ev)
            self.log_eventos.append(f"Día {self.t:.1f}: termina '{ev.nombre}'.")

        # Posibilidad de un nuevo evento aleatorio
        evento_nuevo = None
        if (not colapso and len(self.eventos_activos) < 2
                and self.rng.random() < self.prob_evento_diaria * dt):
            evento_nuevo = self.rng.choice(CATALOGO_EVENTOS).copia()
            self.eventos_activos.append(evento_nuevo)
            self.num_eventos += 1
            self.log_eventos.append(
                f"Día {self.t:.1f}: ¡Evento! {evento_nuevo.nombre} — {evento_nuevo.descripcion}")

        if colapso:
            self.colapsado = True
            self.causa_colapso = causa
            self.log_eventos.append(f"Día {self.t:.1f}: {causa}")

        self._registrar(evento=evento_nuevo, nota=nota)
        return colapso, evento_nuevo

    def salud_sistema(self):
        """Valor entre 0 y 1: qué tan cerca están x(t) e y(t) de sus valores
        iniciales saludables. Se usa para el puntaje y la barra de salud."""
        x_ratio = self.x / self.x0 if self.x0 else 0
        y_ratio = self.y / self.y0 if self.y0 else 0
        salud_x = max(0.0, 1 - abs(1 - x_ratio))
        salud_y = max(0.0, 1 - abs(1 - y_ratio))
        return max(0.0, min(1.0, (salud_x + salud_y) / 2))

    def _registrar(self, evento, nota):
        self.historial.append({
            "t": round(self.t, 3),
            "x": self.x,
            "y": self.y,
            "evento": evento.nombre if evento else "",
            "nota": nota,
        })

    # ------------------------------------------------------------------
    # Acciones que el jugador puede activar manualmente (parte del "juego")
    # ------------------------------------------------------------------
    def accion_comprar_quinua(self, cantidad):
        """El jugador compra quinua extra a otro proveedor (sube x de golpe)."""
        self.x = min(self.x + cantidad, self.capacidad_silo)

    def accion_mantenimiento_preventivo(self, factor_gamma=0.4, duracion_dias=6):
        """El jugador ordena mantenimiento preventivo: reduce gamma temporalmente."""
        ev = EventoAleatorio("Mantenimiento preventivo (jugador)",
                              "Reduce el desgaste del procesamiento por decisión del jugador.",
                              duracion_dias, tipo="bueno", factor_gamma=factor_gamma)
        self.eventos_activos.append(ev)
        self.log_eventos.append(f"Día {self.t:.1f}: el jugador ordenó mantenimiento preventivo.")

    # ------------------------------------------------------------------
    # Resumen final
    # ------------------------------------------------------------------
    def resumen(self):
        xs = [h["x"] for h in self.historial]
        ys = [h["y"] for h in self.historial]
        return {
            "dias_transcurridos": round(self.t, 1),
            "stock_final": round(self.x, 1),
            "procesamiento_final": round(self.y, 1),
            "stock_maximo": round(max(xs), 1) if xs else 0,
            "stock_minimo": round(min(xs), 1) if xs else 0,
            "procesamiento_maximo": round(max(ys), 1) if ys else 0,
            "procesamiento_minimo": round(min(ys), 1) if ys else 0,
            "puntaje": round(self.puntaje, 1),
            "num_eventos": self.num_eventos,
            "colapsado": self.colapsado,
            "causa_colapso": self.causa_colapso,
        }
