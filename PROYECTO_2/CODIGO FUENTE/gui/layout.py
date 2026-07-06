"""
Módulo de layout dinámico.
Detecta el tamaño real de la pantalla disponible (descontando barra de tareas
y escala DPI de Windows) y expone las constantes de dimensión a todos los módulos.

También permite recalcular el layout cuando el usuario redimensiona o
maximiza la ventana manualmente, mediante set_size().

Uso:
    from gui.layout import W, H, PANEL_W, CHART_H, TOP_H, GRID_W
"""
import pygame
import ctypes
import sys

# ── Intentar deshabilitar el escalado DPI de Windows ──────────────────
# Esto hace que pygame reporte píxeles físicos reales en vez de píxeles
# "lógicos" escalados por Windows, evitando que la ventana se vea borrosa
# en pantallas con escala >100% (125%, 150%, etc). Se intenta con la API
# más moderna primero y se va cayendo a versiones más antiguas.
def _enable_dpi_awareness():
    if sys.platform != "win32":
        return
    try:
        # Windows 10 1703+  (más confiable: per-monitor v2)
        DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = ctypes.c_void_p(-4)
        ctypes.windll.user32.SetProcessDpiAwarenessContext(
            DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
        )
        return
    except Exception:
        pass
    try:
        # Windows 8.1+
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass
    try:
        # Windows Vista+
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


_enable_dpi_awareness()

MIN_W = 900
MIN_H = 600


def _derive(win_w: int, win_h: int) -> dict:
    """Calcula PANEL_W / CHART_H / TOP_H / GRID_W a partir de un tamaño de ventana."""
    win_w = max(MIN_W, win_w)
    win_h = max(MIN_H, win_h)

    panel_w = max(280, min(320, win_w // 4))
    chart_h = max(200, win_h // 3)
    top_h = win_h - chart_h
    grid_w = win_w - panel_w

    return {
        "W": win_w,
        "H": win_h,
        "PANEL_W": panel_w,
        "CHART_H": chart_h,
        "TOP_H": top_h,
        "GRID_W": grid_w,
    }


def compute_layout(margin: int = 40) -> dict:
    """
    Calcula las dimensiones iniciales de ventana a partir del tamaño de
    pantalla disponible. `margin` es el espacio que se resta en cada lado
    para la barra de tareas, etc.
    """
    info = pygame.display.Info()
    raw_w = info.current_w
    raw_h = info.current_h

    win_w = raw_w - margin
    win_h = raw_h - margin * 2
    return _derive(win_w, win_h)


# Se inicializan con valores por defecto; main.py llama a init_layout()
# después de pygame.init() para obtener los valores reales.
W = 1280
H = 800
PANEL_W = 310
CHART_H = 270
TOP_H = H - CHART_H
GRID_W = W - PANEL_W


def init_layout():
    """Llama a esto justo después de pygame.init() para obtener los valores reales."""
    global W, H, PANEL_W, CHART_H, TOP_H, GRID_W
    d = compute_layout()
    W, H, PANEL_W, CHART_H, TOP_H, GRID_W = d["W"], d["H"], d["PANEL_W"], d["CHART_H"], d["TOP_H"], d["GRID_W"]


def set_size(win_w: int, win_h: int):
    """
    Recalcula el layout a partir de un tamaño de ventana explícito.
    Se usa cuando el usuario redimensiona o maximiza la ventana manualmente
    (en ese caso NO hay que volver a consultar pygame.display.Info(), porque
    esa función reporta el tamaño del monitor, no el de la ventana actual).
    """
    global W, H, PANEL_W, CHART_H, TOP_H, GRID_W
    d = _derive(win_w, win_h)
    W, H, PANEL_W, CHART_H, TOP_H, GRID_W = d["W"], d["H"], d["PANEL_W"], d["CHART_H"], d["TOP_H"], d["GRID_W"]

