"""
Pantalla de Comparador de Escenarios.

Muestra las curvas de infectados de hasta 3 simulaciones pasadas
superpuestas en una sola gráfica grande, permitiendo comparar
visualmente distintos parámetros epidemiológicos.
"""
import pygame
import gui.layout as L
from gui import colors
from gui.widgets import Button
from gui.chart import SCENARIO_PALETTE, _smooth

def _W(): return L.W
def _H(): return L.H

# Series que se muestran en el comparador
_SERIES_KEYS = [
    ("infected",   "Infectados"),
    ("recovered",  "Recuperados"),
    ("dead",       "Fallecidos"),
    ("healthy",    "Sanos"),
    ("vaccinated", "Vacunados"),
]

_LINE_COLORS = [
    # (infectados, recuperados, fallecidos, sanos, vacunados)
    ((230,  50,  50), ( 60, 150, 230), ( 90,  90, 100), ( 60, 200, 100), (160,  80, 220)),
    ((255, 180,  60), (100, 220, 200), (160, 100, 255), (255, 230,  80), (200, 130, 255)),
    (( 60, 220, 200), (255, 130,  60), (180,  60,  60), (100, 255, 160), (220, 160, 255)),
]


class ScenarioScreen:
    def __init__(self, scenarios: list):
        self.scenarios  = scenarios
        self.go_back    = False
        self._serie_idx = 0
        self._build_geometry()

    def _build_geometry(self):
        W, H = _W(), _H()
        s    = max(0.7, H / 800)

        self.f_title = pygame.font.SysFont("segoeui", int(23 * s), bold=True)
        self.f_sub   = pygame.font.SysFont("segoeui", int(14 * s), bold=True)
        self.f_label = pygame.font.SysFont("segoeui", int(13 * s))
        self.f_small = pygame.font.SysFont("segoeui", int(12 * s))
        self.f_btn   = pygame.font.SysFont("segoeui", int(13 * s), bold=True)

        self.btn_back = Button(
            (W - 180, H - 48, 170, 36),
            "← Volver",
            colors.ACCENT_DARK, colors.ACCENT, self.f_btn,
        )

        btn_w = max(100, (W - 200) // len(_SERIES_KEYS))
        self.serie_btns = []
        for i, (key, label) in enumerate(_SERIES_KEYS):
            self.serie_btns.append(Button(
                (10 + i * (btn_w + 5), H - 48, btn_w, 36),
                label,
                colors.BG_CARD, colors.ACCENT_DARK, self.f_btn,
            ))

    def rebuild(self):
        """Reconstruye fuentes y botones tras un cambio de tamaño de ventana."""
        self._build_geometry()

    # ──────────────────────────────────────────────────────────────────

    def handle_event(self, event):
        self.btn_back.handle_event(event)
        if self.btn_back.handle_event(event):
            self.go_back = True

        for i, btn in enumerate(self.serie_btns):
            btn.handle_event(event)
            if btn.handle_event(event):
                self._serie_idx = i

    def draw(self, surface: pygame.Surface):
        W, H = _W(), _H()
        surface.fill(colors.BG_DARK)

        hh = max(60, int(H * 0.09))
        pygame.draw.rect(surface, colors.BG_PANEL, (0, 0, W, hh))
        pygame.draw.line(surface, colors.BORDER, (0, hh), (W, hh), 1)

        title = self.f_title.render(
            f"Comparador de Escenarios  —  {len(self.scenarios)} simulación(es)",
            True, colors.TEXT_LIGHT,
        )
        surface.blit(title, (20, int(hh * 0.25)))

        card_y = hh + 8
        card_h = max(80, int(H * 0.13))
        n = max(len(self.scenarios), 1)
        card_w = (W - 20) // n - 10

        for idx, sc in enumerate(self.scenarios):
            col_set = _LINE_COLORS[idx % len(_LINE_COLORS)]
            cx = 10 + idx * (card_w + 10)
            pygame.draw.rect(surface, colors.BG_CARD,
                             (cx, card_y, card_w, card_h), border_radius=8)
            pygame.draw.rect(surface, col_set[0],
                             (cx, card_y, card_w, card_h), 2, border_radius=8)

            name_s = self.f_sub.render(sc["label"], True, colors.TEXT_LIGHT)
            surface.blit(name_s, (cx + 10, card_y + 6))

            p = sc["params"]
            params_txt = (
                f"p_contagio={p['infection_prob']}  "
                f"vacc={int(p.get('vaccinated_ratio', 0) * 100)}%  "
                f"recup={p['recovery_days']}d  "
                f"muerte={p['death_prob']}"
            )
            pt = self.f_small.render(params_txt, True, colors.TEXT_MUTED)
            surface.blit(pt, (cx + 10, card_y + 6 + name_s.get_height() + 2))

            hist = sc["history"]
            peak = max(hist.get("infected", [0]))
            r0   = sc.get("r0", 0.0)
            r0_color = (
                colors.COLOR_INFECTED if r0 > 1.5 else
                colors.COLOR_HEALTHY  if r0 < 1.0 else
                colors.BTN_PAUSE
            )
            r0_s  = self.f_sub.render(f"R₀ = {r0:.2f}", True, r0_color)
            pk_s  = self.f_label.render(f"Pico: {peak}", True, col_set[0])
            row_y = card_y + card_h - r0_s.get_height() - 6
            surface.blit(r0_s, (cx + 10, row_y))
            surface.blit(pk_s, (cx + 10 + r0_s.get_width() + 14, row_y))

        # Gráfica
        chart_y = card_y + card_h + 10
        chart_h = H - chart_y - 56
        chart_rect = pygame.Rect(10, chart_y, W - 20, chart_h)
        self._draw_comparison_chart(surface, chart_rect)

        # Botones de serie y back
        for i, btn in enumerate(self.serie_btns):
            btn.color = colors.ACCENT_DARK if i == self._serie_idx else colors.BG_CARD
            btn.draw(surface)
        self.btn_back.draw(surface)

        hint = self.f_small.render(
            "Selecciona qué métrica comparar  ·  ESC para volver",
            True, colors.TEXT_DIM,
        )
        surface.blit(hint, hint.get_rect(centerx=W // 2, y=H - 14))

    # ──────────────────────────────────────────────────────────────────

    def _draw_comparison_chart(self, surface: pygame.Surface, rect: pygame.Rect):
        pygame.draw.rect(surface, colors.BG_CARD2, rect, border_radius=8)
        pygame.draw.rect(surface, colors.BORDER,   rect, 1, border_radius=8)

        if not self.scenarios:
            msg = self.f_label.render("Sin escenarios guardados aún.", True, colors.TEXT_MUTED)
            surface.blit(msg, msg.get_rect(center=rect.center))
            return

        serie_key, serie_name = _SERIES_KEYS[self._serie_idx]

        # Calcular máximo global para eje Y
        max_val = max(
            max(sc["history"].get(serie_key, [0]) or [0])
            for sc in self.scenarios
        )
        max_val = max(max_val, 1)

        PAD_L, PAD_R, PAD_T, PAD_B = 50, 90, 16, 36
        plot = pygame.Rect(
            rect.x + PAD_L, rect.y + PAD_T,
            rect.width - PAD_L - PAD_R,
            rect.height - PAD_T - PAD_B,
        )

        # Cuadrícula horizontal
        for i in range(6):
            gy  = plot.bottom - int(i / 5 * plot.height)
            val = int(i / 5 * max_val)
            pygame.draw.line(surface, colors.BORDER, (plot.left, gy), (plot.right, gy), 1)
            lbl = self.f_label.render(str(val), True, colors.TEXT_LIGHT)
            surface.blit(lbl, (rect.x + 2, gy - lbl.get_height() // 2))

        # Ejes
        pygame.draw.line(surface, colors.BORDER_BRIGHT,
                         (plot.left, plot.top), (plot.left, plot.bottom), 2)
        pygame.draw.line(surface, colors.BORDER_BRIGHT,
                         (plot.left, plot.bottom), (plot.right, plot.bottom), 2)
        day_lbl = self.f_label.render("Día →", True, colors.TEXT_LIGHT)
        surface.blit(day_lbl, (plot.right - day_lbl.get_width(), plot.bottom + 5))

        # Título del eje Y
        y_title = self.f_sub.render(serie_name, True, colors.TEXT_LIGHT)
        surface.blit(y_title, (rect.x + 2, rect.y + PAD_T))

        # Curvas de cada escenario
        for idx, sc in enumerate(self.scenarios):
            col_set = _LINE_COLORS[idx % len(_LINE_COLORS)]
            color   = col_set[self._serie_idx]
            raw     = sc["history"].get(serie_key, [])
            if not raw:
                continue
            data = _smooth(raw, 3)
            n    = len(data)
            pts  = [
                (
                    plot.left  + int(i / max(n - 1, 1) * plot.width),
                    max(plot.top, min(plot.bottom,
                        plot.bottom - int(v / max_val * plot.height)))
                )
                for i, v in enumerate(data)
            ]
            if len(pts) >= 2:
                pygame.draw.lines(surface, color, False, pts, 3)

            # Etiqueta al final de la curva: nombre corto (E1, E2, …) en blanco, fuente grande
            if pts:
                lx, ly = pts[-1]
                short_name = f"E{idx + 1}"
                name_s = self.f_sub.render(short_name, True, colors.TEXT_LIGHT)
                surface.blit(name_s, (lx + 6, max(plot.top, ly - name_s.get_height() // 2)))

        # Cuadrícula vertical (cada 20%)
        max_days = max(
            len(sc["history"].get(serie_key, [])) for sc in self.scenarios
        )
        for i in range(1, 5):
            gx      = plot.left + int(i / 5 * plot.width)
            day_val = int(i / 5 * max_days)
            pygame.draw.line(surface, colors.BORDER, (gx, plot.top), (gx, plot.bottom), 1)
            dl = self.f_label.render(f"d{day_val}", True, colors.TEXT_LIGHT)
            surface.blit(dl, (gx - dl.get_width() // 2, plot.bottom + 5))
