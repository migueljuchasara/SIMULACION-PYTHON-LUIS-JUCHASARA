"""
Gráfico de evolución epidémica — personas por día.
Soporta un historial propio (simulación en curso) y opcionalmente
historials de escenarios anteriores superpuestos con líneas discontinuas.
"""
import pygame
from gui.colors import (
    BG_CARD2, BORDER, BORDER_BRIGHT,
    TEXT_MUTED, TEXT_DIM, TEXT_LIGHT,
    COLOR_HEALTHY, COLOR_INFECTED, COLOR_RECOVERED,
    COLOR_DEAD, COLOR_VACCINATED,
)

# Series que se dibujan en el gráfico principal
MAIN_SERIES = [
    ("infected",   COLOR_INFECTED,   "Infectados"),
    ("healthy",    COLOR_HEALTHY,    "Sanos"),
    ("recovered",  COLOR_RECOVERED,  "Recuperados"),
    ("dead",       COLOR_DEAD,       "Fallecidos"),
    ("vaccinated", COLOR_VACCINATED, "Vacunados"),
]

# Colores tenues para curvas de escenarios pasados (solo infectados)
SCENARIO_PALETTE = [
    (255, 180,  60),   # naranja
    (180, 100, 255),   # violeta
    ( 60, 220, 200),   # cian
]


def _smooth(data: list, k: int = 3) -> list:
    if len(data) < k:
        return data
    half = k // 2
    return [
        sum(data[max(0, i - half): min(len(data), i + half + 1)])
        / (min(len(data), i + half + 1) - max(0, i - half))
        for i in range(len(data))
    ]


def draw_chart(
    surface: pygame.Surface,
    rect: pygame.Rect,
    history: dict,
    max_pop: int,
    past_scenarios: list | None = None,   # lista de (label, history_dict)
    font_label: pygame.font.Font | None = None,
    font_small: pygame.font.Font | None = None,
):
    """
    Dibuja el gráfico de evolución epidémica.

    past_scenarios : lista de tuplas (label_str, history_dict) para
                     superponer curvas de infectados de ejecuciones anteriores.
    """
    if font_label is None:
        font_label = pygame.font.SysFont("segoeui", 12)
    if font_small is None:
        font_small = pygame.font.SysFont("segoeui", 11)

    # Fuente de la leyenda: más grande y en negrita para que se lea bien
    # sin importar el tamaño de la ventana (mínimo 14px).
    legend_font = pygame.font.SysFont("segoeui", max(14, int(rect.height * 0.05)), bold=True)

    # Fondo
    pygame.draw.rect(surface, BG_CARD2, rect, border_radius=8)
    pygame.draw.rect(surface, BORDER,   rect, 1, border_radius=8)

    n = len(history.get("infected", []))
    if n < 2:
        msg = font_label.render("Iniciando simulación…", True, TEXT_MUTED)
        surface.blit(msg, msg.get_rect(center=rect.center))
        return

    # ── Leyenda horizontal (una sola línea, ajustada por ancho) ───────
    legend_items = [(color, label) for _key, color, label in MAIN_SERIES]
    if past_scenarios:
        for idx, (sc_label, _) in enumerate(past_scenarios):
            sc_color = SCENARIO_PALETTE[idx % len(SCENARIO_PALETTE)]
            legend_items.append((sc_color, f"↺ {sc_label}"))

    item_gap   = 22
    swatch_w   = 16
    text_gap   = 6
    avail_w    = rect.width - 20
    rendered   = [(color, label, legend_font.render(label, True, TEXT_MUTED))
                  for color, label in legend_items]
    item_widths = [swatch_w + text_gap + txt.get_width() for _, _, txt in rendered]

    # Calcular en cuántas filas entra la leyenda (normalmente 1 sola).
    rows, cur_w, cur_row = [], 0, []
    for (color, label, txt), w in zip(rendered, item_widths):
        if cur_row and cur_w + item_gap + w > avail_w:
            rows.append(cur_row)
            cur_row, cur_w = [], 0
        cur_row.append((color, label, txt))
        cur_w += (item_gap if cur_row[:-1] else 0) + w
    if cur_row:
        rows.append(cur_row)

    legend_row_h = legend_font.get_height() + 6
    legend_h     = len(rows) * legend_row_h + 8

    # Márgenes internos (PAD_T deja lugar para la leyenda arriba del gráfico)
    PAD_L, PAD_R, PAD_T, PAD_B = 46, 14, legend_h + 8, 30
    plot = pygame.Rect(
        rect.x + PAD_L,
        rect.y + PAD_T,
        rect.width  - PAD_L - PAD_R,
        rect.height - PAD_T - PAD_B,
    )

    # Dibujar la leyenda ahora que sabemos su posición.
    ly = rect.y + 6
    for row in rows:
        lx = rect.x + 10
        for color, label, txt in row:
            pygame.draw.line(surface, color, (lx, ly + legend_font.get_height() // 2),
                             (lx + swatch_w, ly + legend_font.get_height() // 2), 3)
            surface.blit(txt, (lx + swatch_w + text_gap, ly))
            lx += swatch_w + text_gap + txt.get_width() + item_gap
        ly += legend_row_h

    # ── Cuadrícula horizontal ──────────────────────────────────────────
    N_H = 5
    for i in range(N_H + 1):
        gy  = plot.bottom - int(i / N_H * plot.height)
        val = int(i / N_H * max_pop)
        pygame.draw.line(surface, BORDER, (plot.left, gy), (plot.right, gy), 1)
        lbl = font_label.render(str(val), True, TEXT_LIGHT)
        surface.blit(lbl, (rect.x + 2, gy - lbl.get_height() // 2))

    # ── Cuadrícula vertical (cada 20% del eje X) ──────────────────────
    for i in range(1, 5):
        gx      = plot.left + int(i / 5 * plot.width)
        day_val = int(i / 5 * (n - 1))
        pygame.draw.line(surface, BORDER, (gx, plot.top), (gx, plot.bottom), 1)
        dlbl = font_label.render(f"d{day_val}", True, TEXT_LIGHT)
        surface.blit(dlbl, (gx - dlbl.get_width() // 2, plot.bottom + 5))

    # ── Ejes ──────────────────────────────────────────────────────────
    pygame.draw.line(surface, BORDER_BRIGHT, (plot.left, plot.top), (plot.left, plot.bottom), 2)
    pygame.draw.line(surface, BORDER_BRIGHT, (plot.left, plot.bottom), (plot.right, plot.bottom), 2)
    day_x_lbl = font_label.render("Día →", True, TEXT_LIGHT)
    surface.blit(day_x_lbl, (plot.right - day_x_lbl.get_width(), plot.bottom + 5))

    def to_screen(i_val, val, n_total):
        x = plot.left  + int(i_val / max(n_total - 1, 1) * plot.width)
        y = plot.bottom - int(val   / max(max_pop, 1)      * plot.height)
        return (x, max(plot.top, min(plot.bottom, y)))

    # ── Escenarios pasados (solo curva de infectados, línea discontinua) ──
    if past_scenarios:
        for idx, (sc_label, sc_hist) in enumerate(past_scenarios):
            sc_color = SCENARIO_PALETTE[idx % len(SCENARIO_PALETTE)]
            sc_data  = _smooth(sc_hist.get("infected", []), 3)
            sc_n     = len(sc_data)
            if sc_n < 2:
                continue
            pts = [to_screen(i, v, sc_n) for i, v in enumerate(sc_data)]
            # Línea discontinua: segmentos alternados
            for j in range(0, len(pts) - 1, 2):
                pygame.draw.line(surface, sc_color, pts[j], pts[min(j + 1, len(pts) - 1)], 2)

    # ── Área rellena bajo curva de infectados (escenario actual) ──────
    inf_data = _smooth(history.get("infected", []), 3)
    if len(inf_data) >= 2:
        fill_pts = [to_screen(i, v, n) for i, v in enumerate(inf_data)]
        poly = (
            [fill_pts[0]]
            + fill_pts
            + [(fill_pts[-1][0], plot.bottom), (fill_pts[0][0], plot.bottom)]
        )
        fs = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.polygon(
            fs, (*COLOR_INFECTED, 30),
            [(p[0] - rect.x, p[1] - rect.y) for p in poly],
        )
        surface.blit(fs, (rect.x, rect.y))

    # ── Líneas del escenario actual ────────────────────────────────────
    for key, color, _lbl in MAIN_SERIES:
        raw = history.get(key, [])
        if not raw:
            continue
        data = _smooth(raw, 3)
        pts  = [to_screen(i, v, n) for i, v in enumerate(data)]
        if len(pts) >= 2:
            pygame.draw.lines(surface, color, False, pts, 2)
        if pts:
            pygame.draw.circle(surface, color,      pts[-1], 4)
            pygame.draw.circle(surface, TEXT_LIGHT, pts[-1], 2)
