"""
Pantalla de configuración de parámetros.
Diseño oscuro premium con dos columnas de sliders.
Las dimensiones se adaptan al tamaño real de pantalla (gui.layout).
"""
import pygame
import gui.layout as L
from gui import colors
from gui.widgets import Button, Slider

# Para importación desde main.py (valores actualizados tras init_layout)
CONFIG_W = property(lambda: L.W)
CONFIG_H = property(lambda: L.H)


class ConfigScreen:
    def __init__(self):
        self.ready = False
        self._build_geometry()

    # ──────────────────────────────────────────────────────────────────
    # Geometría (fuentes, sliders, botón) — se puede reconstruir cuando
    # la ventana cambia de tamaño, preservando los valores ya elegidos.
    # ──────────────────────────────────────────────────────────────────

    def _build_geometry(self, preserved_values=None):
        W = L.W
        H = L.H
        s = max(0.7, H / 760)   # factor de escala

        self.font_title = pygame.font.SysFont("segoeui", int(28 * s), bold=True)
        self.font_sub   = pygame.font.SysFont("segoeui", int(15 * s), bold=True)
        self.font_label = pygame.font.SysFont("segoeui", int(15 * s))
        self.font_small = pygame.font.SysFont("segoeui", int(13 * s))
        self.font_badge = pygame.font.SysFont("segoeui", int(15 * s), bold=True)

        header_h = max(100, int(H * 0.16))
        btn_h    = max(44, int(H * 0.065))
        btn_margin = btn_h + 36          # espacio reservado abajo para botón + nota

        # Tarjetas: ocupan todo el espacio entre cabecera y botón
        card_margin = int(W * 0.03)
        card_w      = int(W * 0.41)
        card_y      = header_h + int(H * 0.025)
        card_h      = H - card_y - btn_margin

        # Parámetros de posición de sliders dentro de las tarjetas
        padding_x   = int(card_w * 0.06)      # margen horizontal interno
        padding_top = int(card_h * 0.12)       # espacio para el título de la tarjeta
        sw          = card_w - padding_x * 2   # ancho del slider

        col_a = card_margin + padding_x
        col_b = W // 2 + card_margin // 2 + padding_x

        n_sliders = 5
        # Distribuye los sliders uniformemente dentro del área útil de la tarjeta
        usable_h = card_h - padding_top - int(card_h * 0.05)   # margen inferior
        gap      = usable_h // n_sliders

        y0 = card_y + padding_top

        self._W = W
        self._H = H
        self._header_h  = header_h
        self._card_y    = card_y
        self._card_h    = card_h
        self._card_w    = card_w
        self._card_margin = card_margin

        self.sliders = [
            # Columna A
            Slider(col_a, y0,              sw, "Filas de la cuadrícula",    10, 120, 60,  is_int=True,  font=self.font_label),
            Slider(col_a, y0 + gap,        sw, "Columnas de la cuadrícula", 10, 120, 60,  is_int=True,  font=self.font_label),
            Slider(col_a, y0 + gap * 2,    sw, "Infectados iniciales",       1, 200,  5,  is_int=True,  font=self.font_label),
            Slider(col_a, y0 + gap * 3,    sw, "Días simulados",            10, 600, 200, is_int=True,  font=self.font_label),
            Slider(col_a, y0 + gap * 4,    sw, "Velocidad (pasos/seg)",      1,  60,  8,  is_int=True,  font=self.font_label),
            # Columna B
            Slider(col_b, y0,              sw, "Probabilidad de contagio",  0.0, 1.0, 0.30, font=self.font_label),
            Slider(col_b, y0 + gap,        sw, "Días para recuperarse",       1,  40,  10, is_int=True,  font=self.font_label),
            Slider(col_b, y0 + gap * 2,    sw, "Prob. fallecimiento / día", 0.0, 0.20, 0.02, font=self.font_label),
            Slider(col_b, y0 + gap * 3,    sw, "Días de inmunidad (0=∞)",    0,  90,  20, is_int=True,  font=self.font_label),
            Slider(col_b, y0 + gap * 4,    sw, "% población vacunada",      0.0, 0.80, 0.20, font=self.font_label),
        ]

        # Restaurar valores previos (al redimensionar la ventana no se
        # deben perder los ajustes que ya había elegido el usuario).
        if preserved_values is not None:
            for slider, value in zip(self.sliders, preserved_values):
                slider.value = value

        btn_w = max(220, int(W * 0.2))
        self.btn_start = Button(
            ((W - btn_w) // 2, H - btn_h - 20, btn_w, btn_h),
            "▶   Iniciar Simulación",
            colors.BTN_START, colors.BTN_START_H,
            self.font_sub,
        )

    def rebuild(self):
        """Reconstruye la geometría tras un cambio de tamaño de ventana."""
        preserved = [s.value for s in self.sliders]
        self._build_geometry(preserved_values=preserved)

    # ──────────────────────────────────────────────────────────────────

    def handle_event(self, event):
        for s in self.sliders:
            s.handle_event(event)
        if self.btn_start.handle_event(event):
            self.ready = True

    def draw(self, surface: pygame.Surface):
        W, H = self._W, self._H
        hh   = self._header_h
        surface.fill(colors.BG_DARK)

        # Cabecera
        pygame.draw.rect(surface, colors.BG_PANEL, (0, 0, W, hh))
        pygame.draw.line(surface, colors.BORDER, (0, hh), (W, hh), 1)

        cx = W // 2
        pygame.draw.circle(surface, colors.COLOR_INFECTED, (cx - int(W * 0.18), int(hh * 0.42)), 9)
        title = self.font_title.render("Simulación COVID — Autómatas Celulares", True, colors.TEXT_LIGHT)
        surface.blit(title, title.get_rect(centerx=cx, y=int(hh * 0.12)))

        sub = self.font_small.render(
            "Ajusta los parámetros del modelo epidemiológico y presiona 'Iniciar Simulación'",
            True, colors.TEXT_MUTED,
        )
        surface.blit(sub, sub.get_rect(centerx=cx, y=int(hh * 0.58)))

        badges = [
            ("● Sano",       colors.COLOR_HEALTHY),
            ("● Infectado",  colors.COLOR_INFECTED),
            ("● Recuperado", colors.COLOR_RECOVERED),
            ("● Fallecido",  colors.COLOR_DEAD),
            ("● Vacunado",   colors.COLOR_VACCINATED),
        ]
        bx = int(W * 0.04)
        by = int(hh * 0.78)
        for label, col in badges:
            b = self.font_badge.render(label, True, col)
            surface.blit(b, (bx, by))
            bx += b.get_width() + int(W * 0.035)

        # Tarjetas de sección (dimensiones calculadas en _build_geometry)
        card_margin = self._card_margin
        card_w      = self._card_w
        card_h      = self._card_h
        card_y      = self._card_y
        card_a = pygame.Rect(card_margin, card_y, card_w, card_h)
        card_b = pygame.Rect(W // 2 + card_margin // 2, card_y, card_w, card_h)
        for card in (card_a, card_b):
            pygame.draw.rect(surface, colors.BG_CARD, card, border_radius=10)
            pygame.draw.rect(surface, colors.BORDER,  card, 1, border_radius=10)

        # Títulos dentro de la tarjeta (padding interno de 10px)
        title_pad = 10
        ta = self.font_sub.render("🔢  Parámetros de Población", True, colors.ACCENT)
        tb = self.font_sub.render("🦠  Parámetros Epidemiológicos", True, colors.ACCENT)
        surface.blit(ta, (card_a.x + title_pad, card_a.y + title_pad))
        surface.blit(tb, (card_b.x + title_pad, card_b.y + title_pad))

        for s in self.sliders:
            s.draw(surface)

        self.btn_start.draw(surface)

        note = self.font_small.render(
            "Vacunados se contagian con sólo el 15% de la probabilidad normal  ·  ESC para salir",
            True, colors.TEXT_DIM,
        )
        surface.blit(note, note.get_rect(centerx=W // 2, y=H - 14))

    def get_params(self) -> dict:
        s = self.sliders
        return {
            "rows":             int(s[0].value),
            "cols":             int(s[1].value),
            "initial_infected": int(s[2].value),
            "max_days":         int(s[3].value),
            "speed":            int(s[4].value),
            "infection_prob":   round(s[5].value, 3),
            "recovery_days":    int(s[6].value),
            "death_prob":       round(s[7].value, 4),
            "immunity_days":    int(s[8].value),
            "vaccinated_ratio": round(s[9].value, 3),
        }
