"""
Estados posibles de cada celda en la simulación.
"""
from enum import IntEnum


class State(IntEnum):
    VACCINATED = 0   # Persona vacunada (baja probabilidad de contagio)
    HEALTHY    = 1   # Persona sana (susceptible)
    INFECTED   = 2   # Persona infectada
    RECOVERED  = 3   # Persona recuperada (inmune temporal)
    DEAD       = 4   # Persona fallecida


# Colores RGB asociados a cada estado
STATE_COLORS = {
    State.VACCINATED: (160,  80, 220),   # Morado
    State.HEALTHY:    ( 60, 200, 100),   # Verde vivo
    State.INFECTED:   (230,  50,  50),   # Rojo
    State.RECOVERED:  ( 60, 150, 230),   # Azul cielo
    State.DEAD:       ( 75,  75,  85),   # Gris oscuro
}

STATE_LABELS = {
    State.VACCINATED: "Vacunado",
    State.HEALTHY:    "Sano",
    State.INFECTED:   "Infectado",
    State.RECOVERED:  "Recuperado",
    State.DEAD:       "Fallecido",
}
