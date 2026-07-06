"""
Simulación de COVID con Autómatas Celulares
===========================================
Punto de entrada principal.

Flujo:
  CONFIG  ──►  SIMULATION  ──►  (nueva config / comparador / salir)

Dependencias:
    pip install pygame numpy
"""
import os
import sys
import ctypes
import pygame

# ── DPI awareness ANTES de importar/inicializar pygame ────────────────
# 1) Variable de entorno que lee SDL2 al crear la ventana (la forma más
#    confiable de evitar que Windows reescale la ventana y se vea borrosa).
if sys.platform == "win32":
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")

    # 2) Refuerzo por ctypes, por si la variable de entorno no es soportada
    #    por la versión de SDL incluida con pygame.
    try:
        DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = ctypes.c_void_p(-4)
        ctypes.windll.user32.SetProcessDpiAwarenessContext(
            DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
        )
    except Exception:
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

# Inicializar pygame primero para que display.Info() sea válido
pygame.init()

# ── Calcular layout según pantalla real ───────────────────────────────
import gui.layout as L
L.init_layout()   # actualiza W, H, PANEL_W, etc.

from gui.config_screen   import ConfigScreen
from gui.sim_screen      import SimScreen
from gui.scenario_screen import ScenarioScreen

FPS           = 60
TITLE         = "Simulación COVID — Autómatas Celulares"
MAX_SCENARIOS = 3


def create_icon() -> pygame.Surface:
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.circle(s, (230, 50, 50),   (16, 16), 13)
    pygame.draw.circle(s, (255, 120, 120), (16, 16),  7)
    return s


def apply_resize(new_w: int, new_h: int) -> pygame.Surface:
    """Recalcula el layout global y recrea la superficie de la ventana."""
    new_w = max(L.MIN_W, new_w)
    new_h = max(L.MIN_H, new_h)
    L.set_size(new_w, new_h)
    return pygame.display.set_mode((L.W, L.H), pygame.RESIZABLE)


def _get_resize_size(event):
    """Extrae (w, h) del evento de redimensionado, si corresponde."""
    if event.type == pygame.VIDEORESIZE:
        return event.w, event.h
    if hasattr(pygame, "WINDOWRESIZED") and event.type == pygame.WINDOWRESIZED:
        return event.x, event.y
    return None


def run_config(screen: pygame.Surface, clock: pygame.time.Clock) -> tuple:
    cfg = ConfigScreen()
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None, screen
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None, screen
            size = _get_resize_size(event)
            if size is not None:
                screen = apply_resize(*size)
                cfg.rebuild()
                continue
            cfg.handle_event(event)
        cfg.draw(screen)
        pygame.display.flip()
        if cfg.ready:
            return cfg.get_params(), screen


def run_simulation(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    params: dict,
    saved_scenarios: list,
) -> tuple:
    past = [(sc["label"], sc["history"]) for sc in saved_scenarios]
    sim  = SimScreen(params, past_scenarios=past)

    while True:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", screen
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "config", screen
            size = _get_resize_size(event)
            if size is not None:
                screen = apply_resize(*size)
                sim.rebuild()
                continue
            sim.handle_event(event)

        sim.update(dt)
        sim.draw(screen)
        pygame.display.flip()

        if sim.save_scenario:
            sim.save_scenario = False
            # Verificar que este escenario (mismos params) no esté ya guardado
            already_saved = any(
                sc["params"] == params for sc in saved_scenarios
            )
            if not already_saved:
                if len(saved_scenarios) >= MAX_SCENARIOS:
                    saved_scenarios.pop(0)
                n     = len(saved_scenarios) + 1
                p     = params
                label = (
                    f"E{n}: p={p['infection_prob']} "
                    f"vacc={int(p.get('vaccinated_ratio', 0)*100)}% "
                    f"rec={p['recovery_days']}d"
                )
                saved_scenarios.append({
                    "label":   label,
                    "params":  dict(params),
                    "history": {k: list(v) for k, v in sim.grid.history.items()},
                    "r0":      sim.grid.get_r0(),
                })
                sim.past_scenarios = [(sc["label"], sc["history"]) for sc in saved_scenarios]
            sim.scenario_already_saved = already_saved
            sim._update_btn_states()

        if sim.go_compare:
            sim.go_compare = False
            result, screen = run_comparator(screen, clock, saved_scenarios)
            if result == "quit":
                return "quit", screen

        if sim.go_config:
            return "config", screen


def run_comparator(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    saved_scenarios: list,
) -> tuple:
    sc_screen = ScenarioScreen(saved_scenarios)
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", screen
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "back", screen
            size = _get_resize_size(event)
            if size is not None:
                screen = apply_resize(*size)
                sc_screen.rebuild()
                continue
            sc_screen.handle_event(event)
        sc_screen.draw(screen)
        pygame.display.flip()
        if sc_screen.go_back:
            return "back", screen


def main():
    pygame.display.set_caption(TITLE)
    pygame.display.set_icon(create_icon())

    # Crear ventana con el tamaño calculado dinámicamente.
    # RESIZABLE habilita los botones de maximizar/restaurar y permite
    # arrastrar los bordes; minimizar ya funciona siempre en Windows.
    screen = pygame.display.set_mode((L.W, L.H), pygame.RESIZABLE)
    clock  = pygame.time.Clock()

    saved_scenarios: list = []

    while True:
        params, screen = run_config(screen, clock)
        if params is None:
            break

        result, screen = run_simulation(screen, clock, params, saved_scenarios)
        if result == "quit":
            break

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
