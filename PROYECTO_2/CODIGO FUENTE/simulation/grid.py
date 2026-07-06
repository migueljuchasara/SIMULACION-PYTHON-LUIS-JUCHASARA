"""
Módulo de la cuadrícula del autómata celular.
Contiene la lógica de inicialización, reglas de transición y cálculo de R₀.
"""
import random
import numpy as np
from simulation.states import State


class Grid:
    """
    Cuadrícula que representa la población.

    Reglas de transición (aplicadas simultáneamente cada día):
    ──────────────────────────────────────────────────────────
    1. VACCINATED → puede infectarse con prob. reducida al 15% de la normal.
    2. HEALTHY    → puede infectarse si vecinos infectados existen.
                    Prob. acumulada = 1 − (1 − p)^n_infectados.
    3. INFECTED   → probabilidad `death_prob` de morir → DEAD.
                    Si sobrevive ≥ `recovery_days` días → RECOVERED.
    4. RECOVERED  → inmune `immunity_days` días, luego → HEALTHY.
                    Si immunity_days = 0, inmunidad permanente.
    5. DEAD       → estado absorbente.
    """

    VACCINE_REDUCTION = 0.15

    def __init__(self, rows: int, cols: int, params: dict):
        self.rows   = rows
        self.cols   = cols
        self.params = params

        self.cells         = np.full((rows, cols), State.HEALTHY, dtype=np.int8)
        self.days_in_state = np.zeros((rows, cols), dtype=np.int16)

        # Para el cálculo de R₀: contagios generados por cada infectado
        self._new_infections_today = 0   # contagios nuevos en el paso actual
        self._total_infections     = 0   # total acumulado desde el inicio
        self._total_infected_days  = 0   # suma de días que celdas estuvieron infectadas

        self._place_vaccinated()
        self._place_initial_infected()

        # Historial para la gráfica
        self.history = {
            "healthy":    [],
            "infected":   [],
            "recovered":  [],
            "dead":       [],
            "vaccinated": [],
            "r0":         [],   # R₀ estimado por día
        }
        self._record_history()

    # ──────────────────────────────────────────────────────────────────
    # Inicialización
    # ──────────────────────────────────────────────────────────────────

    def _place_vaccinated(self):
        vacc_ratio = self.params.get("vaccinated_ratio", 0.0)
        if vacc_ratio <= 0:
            return
        total  = self.rows * self.cols
        n_vacc = int(total * vacc_ratio)
        idxs   = random.sample(range(total), n_vacc)
        for idx in idxs:
            r, c = divmod(idx, self.cols)
            self.cells[r, c] = State.VACCINATED

    def _place_initial_infected(self):
        n = self.params["initial_infected"]
        candidates = [
            (r, c) for r in range(self.rows) for c in range(self.cols)
            if self.cells[r, c] == State.HEALTHY
        ]
        n = min(n, len(candidates))
        for r, c in random.sample(candidates, n):
            self.cells[r, c]         = State.INFECTED
            self.days_in_state[r, c] = 1
        self._total_infections = n

    # ──────────────────────────────────────────────────────────────────
    # Paso de simulación
    # ──────────────────────────────────────────────────────────────────

    def step(self):
        infection_prob = self.params["infection_prob"]
        recovery_days  = self.params["recovery_days"]
        death_prob     = self.params["death_prob"]
        immunity_days  = self.params["immunity_days"]

        new_cells = self.cells.copy()
        new_days  = self.days_in_state.copy()
        new_inf   = 0

        for r in range(self.rows):
            for c in range(self.cols):
                state = self.cells[r, c]

                if state == State.DEAD:
                    continue

                elif state in (State.HEALTHY, State.VACCINATED):
                    n_inf = self._count_infected_neighbors(r, c)
                    if n_inf > 0:
                        p = infection_prob if state == State.HEALTHY \
                            else infection_prob * self.VACCINE_REDUCTION
                        if random.random() < 1 - (1 - p) ** n_inf:
                            new_cells[r, c] = State.INFECTED
                            new_days[r, c]  = 1
                            new_inf += 1

                elif state == State.INFECTED:
                    if random.random() < death_prob:
                        new_cells[r, c] = State.DEAD
                        new_days[r, c]  = 0
                    else:
                        new_days[r, c] = self.days_in_state[r, c] + 1
                        if new_days[r, c] >= recovery_days:
                            new_cells[r, c] = State.RECOVERED
                            new_days[r, c]  = 1

                elif state == State.RECOVERED:
                    if immunity_days > 0:
                        new_days[r, c] = self.days_in_state[r, c] + 1
                        if new_days[r, c] > immunity_days:
                            new_cells[r, c] = State.HEALTHY
                            new_days[r, c]  = 0

        # Acumular métricas para R₀
        self._new_infections_today  = new_inf
        self._total_infections     += new_inf
        # Días-infectado acumulados (para el denominador de R₀)
        self._total_infected_days  += int(np.sum(self.cells == State.INFECTED))

        self.cells         = new_cells
        self.days_in_state = new_days
        self._record_history()

    def _count_infected_neighbors(self, r: int, c: int) -> int:
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.cells[nr, nc] == State.INFECTED:
                        count += 1
        return count

    # ──────────────────────────────────────────────────────────────────
    # R₀ estimado
    # ──────────────────────────────────────────────────────────────────

    def get_r0(self) -> float:
        """
        Estima R₀ como:
            R₀ ≈ (total_contagios / total_dias_infectado) × recovery_days

        Interpretación: número promedio de personas que contagia
        un infectado durante todo su período infeccioso.
        Devuelve 0.0 si no hay datos suficientes.
        """
        if self._total_infected_days == 0:
            return 0.0
        daily_rate = self._total_infections / self._total_infected_days
        return round(daily_rate * self.params["recovery_days"], 2)

    # ──────────────────────────────────────────────────────────────────
    # Estadísticas
    # ──────────────────────────────────────────────────────────────────

    def _record_history(self):
        counts = self.get_counts()
        for k in ("healthy", "infected", "recovered", "dead", "vaccinated"):
            self.history[k].append(counts[k])
        self.history["r0"].append(self.get_r0())

    def get_counts(self) -> dict:
        return {
            "healthy":    int(np.sum(self.cells == State.HEALTHY)),
            "infected":   int(np.sum(self.cells == State.INFECTED)),
            "recovered":  int(np.sum(self.cells == State.RECOVERED)),
            "dead":       int(np.sum(self.cells == State.DEAD)),
            "vaccinated": int(np.sum(self.cells == State.VACCINATED)),
        }

    def is_over(self) -> bool:
        return int(np.sum(self.cells == State.INFECTED)) == 0
