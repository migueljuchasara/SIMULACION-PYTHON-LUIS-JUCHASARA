"""
Pantalla principal de simulación.

Layout (dinámico, calculado en gui.layout):
  ┌─────────────────────────┬────────────────────┐
  │                         │ Controles          │
  │   CUADRÍCULA            │ Día / R₀           │  ← TOP_H px
  │   (autómata celular)    │ Contadores         │
  │                         │ Leyenda            │
  ├─────────────────────────┴────────────────────┤
  │   GRÁFICA  — Evolución de la epidemia        │  ← CHART_H px
  └──────────────────────────────────────────────┘
"""
import pygame
import gui.layout as L
from simulation.states import State, STATE_COLORS
from simulation.grid import Grid
from gui import colors
from gui.widgets import Button
from gui.chart import draw_chart

# Alias de módulo importados en tiempo de ejecución (valores actualizados por init_layout)
def _W():       return L.W
def _H():       return L.H
def _PANEL_W(): return L.PANEL_W
def _CHART_H(): return L.CHART_H
def _TOP_H():   return L.TOP_H
def _GRID_W():  return L.GRID_W

# Exportadas para main.py
WINDOW_W = property(lambda: L.W)
WINDOW_H = property(lambda: L.H)


class SimScreen:
    def __init__(self, params: dict, past_scenarios: list | None = None):
        self.params         = params
        self.past_scenarios = past_scenarios or []
        self.grid           = None
        self.running        = False
        self.finished       = False
        self.day            = 0
        self.go_config      = False
        self.save_scenario  = False
        self.go_compare     = False
        self._step_accum    = 0.0
        self.scenario_already_saved = False  # se actualiza desde main.py
        self._active_tab    = 0  # 0 = Grid, 1 = Evolución

        self._build_fonts()
        self._build_buttons()
        self._init_grid()

    def rebuild(self):
        """
        Reconstruye fuentes y botones tras un cambio de tamaño de ventana,
        SIN reiniciar la simulación (se conservan grid, día e historial).
        """
        self._build_fonts()
        self._build_buttons()
        self._update_btn_states()

    # ──────────────────────────────────────────────────────────────────
    # Setup
    # ──────────────────────────────────────────────────────────────────

    def _build_fonts(self):
        # Escalar fuentes según alto de ventana
        h = _H()
        s = max(0.7, h / 800)
        self.f_title = pygame.font.SysFont("segoeui", int(18 * s), bold=True)
        self.f_label = pygame.font.SysFont("segoeui", int(15 * s))
        self.f_small = pygame.font.SysFont("segoeui", int(13 * s))
        self.f_count = pygame.font.SysFont("segoeui", int(23 * s), bold=True)
        self.f_sub   = pygame.font.SysFont("segoeui", int(14 * s), bold=True)
        self.f_day   = pygame.font.SysFont("segoeui", int(29 * s), bold=True)
        self.f_r0    = pygame.font.SysFont("segoeui", int(18 * s))
        self.f_chart = pygame.font.SysFont("segoeui", max(11, int(13 * s)))
        # Fuente ampliada para los textos secundarios del panel derecho
        # (Día/200, estado de R0, mensajes de estado, etiquetas de contadores)
        self.f_panel = pygame.font.SysFont("segoeui", int(17 * s))

    def _build_buttons(self):
        gw = _GRID_W()
        pw = _PANEL_W()
        h  = _H()
        # 7 botones; altura proporcional a ventana
        n_btns = 7
        avail  = min(_H() - 10, h // 2)
        bh     = max(26, min(34, (avail - 10) // n_btns - 4))
        bw     = pw - 12

        defs = [
            ("▶  Iniciar",        colors.BTN_START,   colors.BTN_START_H,  "start"),
            ("⏸  Pausar",         colors.BTN_PAUSE,   colors.BTN_PAUSE_H,  "pause"),
            ("⏭  Un Paso",        colors.BTN_STEP,    colors.BTN_STEP_H,   "step"),
            ("↺  Reiniciar",      colors.BTN_RESET,   colors.BTN_RESET_H,  "reset"),
            ("💾  Guardar Escen.", colors.ACCENT_DARK, colors.ACCENT,       "save"),
            ("📊  Comparador",    (40, 60, 40),        (60, 160, 60),       "compare"),
            ("⚙  Configurar",    (35, 35, 58),         colors.ACCENT_DARK,  "config"),
        ]
        self.btns  = {}
        self._bh   = bh
        for i, (lbl, col, hov, key) in enumerate(defs):
            rect = (gw + 6, 6 + i * (bh + 4), bw, bh)
            self.btns[key] = Button(rect, lbl, col, hov, self.f_sub)

    def _init_grid(self):
        self.grid        = Grid(self.params["rows"], self.params["cols"], self.params)
        self.running     = False
        self.finished    = False
        self.day         = 0
        self._step_accum = 0.0
        self.save_scenario = False
        self._update_btn_states()

    # ──────────────────────────────────────────────────────────────────
    # Eventos
    # ──────────────────────────────────────────────────────────────────

    def handle_event(self, event):
        # Clic en pestañas
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hasattr(self, "_tab_rects"):
                for i, tab_rect in enumerate(self._tab_rects):
                    if tab_rect.collidepoint(event.pos):
                        self._active_tab = i
                        return

        # El panel de controles solo está visible (y activo) en la pestaña "Simulación"
        if self._active_tab != 0:
            return

        for btn in self.btns.values():
            btn.handle_event(event)

        if self.btns["start"].handle_event(event) and not self.finished:
            self.running = True
            self._update_btn_states()
        if self.btns["pause"].handle_event(event):
            self.running = False
            self._update_btn_states()
        if self.btns["step"].handle_event(event) and not self.finished:
            self._do_step()
        if self.btns["reset"].handle_event(event):
            self._init_grid()
        if self.btns["save"].handle_event(event):
            self.save_scenario = True
        if self.btns["compare"].handle_event(event):
            self.go_compare = True
        if self.btns["config"].handle_event(event):
            self.running   = False
            self.go_config = True

    def _update_btn_states(self):
        already = getattr(self, "scenario_already_saved", False)
        self.btns["start"].enabled   = not self.running and not self.finished
        self.btns["pause"].enabled   = self.running
        self.btns["step"].enabled    = not self.running and not self.finished
        self.btns["save"].enabled    = (self.finished or self.day > 0) and not already
        self.btns["compare"].enabled = len(self.past_scenarios) > 0

    # ──────────────────────────────────────────────────────────────────
    # Lógica
    # ──────────────────────────────────────────────────────────────────

    def update(self, dt_ms: float):
        if not self.running or self.finished:
            return
        speed       = max(1, self.params.get("speed", 8))
        ms_per_step = 1000.0 / speed
        self._step_accum += dt_ms
        while self._step_accum >= ms_per_step:
            self._do_step()
            self._step_accum -= ms_per_step
            if self.finished:
                break

    def _do_step(self):
        if self.day >= self.params["max_days"] or self.grid.is_over():
            self.running  = False
            self.finished = True
            self._update_btn_states()
            return
        self.grid.step()
        self.day += 1
        if self.grid.is_over() or self.day >= self.params["max_days"]:
            self.running  = False
            self.finished = True
            self._update_btn_states()

    # ──────────────────────────────────────────────────────────────────
    # Dibujo
    # ──────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface):
        surface.fill(colors.BG_DARK)
        self._draw_tabs(surface)
        if self._active_tab == 0:
            self._draw_panel(surface)
            self._draw_grid(surface)
        else:
            self._draw_chart_zone_full(surface)

    def _draw_tabs(self, surface):
        """Dibuja las pestañas 'Cuadrícula' y 'Evolución' en la zona superior."""
        tab_labels = ["🔲  Simulación", "📈  Evolución"]
        tab_w  = 140
        tab_h  = 28
        tab_y  = 4
        tab_x0 = 8
        gap    = 4

        self._tab_rects = []
        for i, label in enumerate(tab_labels):
            tx = tab_x0 + i * (tab_w + gap)
            rect = pygame.Rect(tx, tab_y, tab_w, tab_h)
            self._tab_rects.append(rect)

            is_active = (i == self._active_tab)
            bg_col    = colors.ACCENT_DARK if is_active else colors.BG_CARD
            border_c  = colors.ACCENT      if is_active else colors.BORDER

            pygame.draw.rect(surface, bg_col,   rect, border_radius=6)
            pygame.draw.rect(surface, border_c, rect, 1, border_radius=6)

            txt_col = colors.TEXT_LIGHT if is_active else colors.TEXT_MUTED
            lbl = self.f_small.render(label, True, txt_col)
            surface.blit(lbl, lbl.get_rect(center=rect.center))

    def _draw_top_zone(self, surface):
        self._draw_grid(surface)
        pygame.draw.line(surface, colors.BORDER,
                         (0, _TOP_H()), (_W(), _TOP_H()), 1)

    # ── Cuadrícula ────────────────────────────────────────────────────

    def _draw_grid(self, surface):
        rows = self.params["rows"]
        cols = self.params["cols"]
        gw, th = _GRID_W(), _H()

        tab_offset = 36   # deja espacio para las pestañas en la parte superior

        lbl = self.f_title.render(
            f"Cuadrícula  {rows}×{cols}  ·  {rows * cols} individuos",
            True, colors.TEXT_DIM,
        )
        label_area = lbl.get_height() + 10   # espacio reservado para el texto ampliado
        content_top = tab_offset + label_area

        margin  = 8
        cell_w  = (gw - 2 * margin) // cols
        cell_h  = (th - content_top - margin) // rows
        cell_sz = max(2, min(cell_w, cell_h))

        grid_px = cols * cell_sz
        grid_py = rows * cell_sz
        off_x   = (gw - grid_px) // 2
        off_y   = content_top + (th - content_top - grid_py) // 2

        pygame.draw.rect(surface, (6, 6, 14),
                         (off_x - 2, off_y - 2, grid_px + 4, grid_py + 4),
                         border_radius=3)

        gap = 1 if cell_sz > 4 else 0
        for r in range(rows):
            for c in range(cols):
                col  = STATE_COLORS[self.grid.cells[r, c]]
                rect = pygame.Rect(
                    off_x + c * cell_sz,
                    off_y + r * cell_sz,
                    cell_sz - gap,
                    cell_sz - gap,
                )
                pygame.draw.rect(surface, col, rect)

        pygame.draw.rect(surface, colors.BORDER_BRIGHT,
                         (off_x - 1, off_y - 1, grid_px + 2, grid_py + 2), 1)

        surface.blit(lbl, (off_x, tab_offset + 4))

    # ── Panel derecho ─────────────────────────────────────────────────

    def _draw_panel(self, surface):
        px = _GRID_W()
        pw = _PANEL_W()
        th = _H()        # panel ocupa toda la altura
        W  = _W()

        pygame.draw.rect(surface, colors.BG_PANEL, (px, 0, pw, th))
        pygame.draw.line(surface, colors.BORDER, (px, 0), (px, th), 1)

        # Botones
        for btn in self.btns.values():
            btn.draw(surface)

        bh = self._bh
        y  = 6 + 7 * (bh + 4) + 6

        self._hline(surface, y)
        y += 5

        # Día
        day_s = self.f_day.render(f"Día {self.day}", True, colors.TEXT_LIGHT)
        surface.blit(day_s, (px + 8, y))
        max_s = self.f_panel.render(f"/ {self.params['max_days']}", True, colors.TEXT_MUTED)
        surface.blit(max_s, (px + 8 + day_s.get_width() + 5, y + 13))
        y += day_s.get_height() + 2

        # Barra de progreso
        pct = self.day / max(self.params["max_days"], 1)
        bw  = pw - 16
        pygame.draw.rect(surface, colors.BG_CARD, (px + 8, y, bw, 5), border_radius=2)
        if pct > 0:
            pygame.draw.rect(surface, colors.ACCENT,
                             (px + 8, y, int(bw * pct), 5), border_radius=2)
        y += 9

        # R₀
        r0_val   = self.grid.get_r0()
        r0_color = (
            colors.COLOR_INFECTED if r0_val > 1.5 else
            colors.COLOR_HEALTHY  if r0_val < 1.0 else
            colors.BTN_PAUSE
        )
        r0_lbl  = self.f_r0.render("R₀ estimado:", True, colors.TEXT_MUTED)
        r0_num  = self.f_title.render(f"{r0_val:.2f}", True, r0_color)
        r0_desc = self.f_panel.render(
            "epidemia activa" if r0_val > 1 else "epidemia en control",
            True, r0_color,
        )
        surface.blit(r0_lbl,  (px + 8, y))
        surface.blit(r0_num,  (px + 8 + r0_lbl.get_width() + 6, y - 2))
        surface.blit(r0_desc, (px + 8, y + r0_lbl.get_height()))
        y += r0_lbl.get_height() + r0_desc.get_height() + 3

        if self.finished:
            fin = self.f_panel.render("✓ Simulación finalizada", True, colors.BTN_START)
            surface.blit(fin, fin.get_rect(centerx=px + pw // 2, y=y))
            y += fin.get_height() + 2

        # Indicador de escenario ya guardado
        if getattr(self, "scenario_already_saved", False):
            saved_lbl = self.f_panel.render("✓ Escenario ya guardado", True, colors.COLOR_RECOVERED)
            surface.blit(saved_lbl, saved_lbl.get_rect(centerx=px + pw // 2, y=y))
            y += saved_lbl.get_height() + 2

        self._hline(surface, y)
        y += 5

        # ── Contadores ────────────────────────────────────────────────
        # Se reserva el espacio necesario DESDE ABAJO para garantizar que
        # los 5 contadores (incluido "Fallecidos") siempre sean visibles,
        # sin importar el tamaño de la ventana. Se dibujan en una sola
        # columna, con texto ampliado.
        counts = self.grid.get_counts()
        items  = [
            ("Sanos",       counts["healthy"],    colors.COLOR_HEALTHY),
            ("Infectados",  counts["infected"],   colors.COLOR_INFECTED),
            ("Recuperados", counts["recovered"],  colors.COLOR_RECOVERED),
            ("Fallecidos",  counts["dead"],       colors.COLOR_DEAD),
            ("Vacunados",   counts["vaccinated"], colors.COLOR_VACCINATED),
        ]
        row_h        = 30
        n_rows       = len(items)          # 1 columna -> 5 filas
        counters_h   = n_rows * row_h + 6
        legend_top_y = y

        # Se ancla el bloque cerca del final del panel (si sobra espacio),
        # pero SIEMPRE se limita a que quepa dentro de "th": así, incluso
        # si el bloque superior (botones/día/R0) ocupó más espacio del
        # esperado en una ventana muy chica, los 5 contadores nunca se
        # cortan ni se salen del panel.
        counters_y = min(max(y, 0), th - counters_h - 4)
        col_w = pw - 16
        for i, (label, val, col) in enumerate(items):
            cx = px + 8
            cy = counters_y + i * row_h
            pygame.draw.rect(surface, col, (cx, cy + 6, 11, 11), border_radius=2)
            lbl_s = self.f_panel.render(label, True, colors.TEXT_MUTED)
            surface.blit(lbl_s, (cx + 18, cy))
            num_s = self.f_count.render(str(val), True, colors.TEXT_LIGHT)
            surface.blit(num_s, (cx + col_w - num_s.get_width() - 4, cy - 2))

        # ── Leyenda (solo si sobra espacio entre el bloque de arriba y
        #    el bloque de contadores; nunca desplaza a los contadores) ──
        legend = [
            (STATE_COLORS[State.HEALTHY],    "Sano — susceptible"),
            (STATE_COLORS[State.INFECTED],   "Infectado — contagia"),
            (STATE_COLORS[State.RECOVERED],  "Recuperado — inmune"),
            (STATE_COLORS[State.DEAD],       "Fallecido — final"),
            (STATE_COLORS[State.VACCINATED], "Vacunado — 85% prot."),
        ]
        ly = legend_top_y
        legend_row_h = self.f_small.get_height() + 4
        legend_bottom_limit = counters_y - 4
        for col, lbl in legend:
            if ly + legend_row_h > legend_bottom_limit:
                break
            pygame.draw.rect(surface, col, (px + 8, ly + 1, 12, 12), border_radius=2)
            txt = self.f_small.render(lbl, True, colors.TEXT_MUTED)
            surface.blit(txt, (px + 25, ly))
            ly += legend_row_h

    # ── Zona de gráfica como pestaña (ocupa toda la zona izquierda) ──

    def _draw_chart_zone_full(self, surface):
        gw = _W()
        th = _H()
        tab_offset = 36

        chart_rect = pygame.Rect(6, tab_offset + 6, gw - 12, th - tab_offset - 12)
        total_pop  = self.params["rows"] * self.params["cols"]
        draw_chart(
            surface, chart_rect,
            self.grid.history,
            total_pop,
            past_scenarios=None,
            font_label=self.f_chart,
            font_small=self.f_chart,
        )

    # ── Zona de gráfica inferior (mantenido por compatibilidad, ya no se usa) ──

    def _draw_chart_zone(self, surface):
        self._draw_chart_zone_full(surface)

    # ── Helper ────────────────────────────────────────────────────────

    def _hline(self, surface, y):
        pygame.draw.line(surface, colors.BORDER,
                         (_GRID_W() + 4, y), (_W() - 4, y), 1)
