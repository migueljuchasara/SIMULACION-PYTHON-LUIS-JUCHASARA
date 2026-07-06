"""
Widgets reutilizables para la interfaz pygame:
  - Button
  - Slider
  - Label
"""
import pygame
from gui.colors import (
    BG_CARD, BORDER, TEXT_LIGHT, TEXT_MUTED, TEXT_DIM,
    ACCENT, ACCENT_HOVER, ACCENT_DARK,
)


class Button:
    def __init__(self, rect, label, color, hover_color, font, text_color=TEXT_LIGHT):
        self.rect        = pygame.Rect(rect)
        self.label       = label
        self.color       = color
        self.hover_color = hover_color
        self.font        = font
        self.text_color  = text_color
        self.hovered     = False
        self.enabled     = True

    def draw(self, surface):
        c = self.hover_color if (self.hovered and self.enabled) else self.color
        if not self.enabled:
            c = tuple(max(v - 60, 0) for v in self.color)
        pygame.draw.rect(surface, c, self.rect, border_radius=8)
        pygame.draw.rect(surface, BORDER, self.rect, 1, border_radius=8)
        txt = self.font.render(self.label, True, self.text_color)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.enabled:
                return True
        return False


class Slider:
    """
    Slider horizontal con etiqueta y valor actual.
    Devuelve el valor float/int en el rango [min_val, max_val].
    """
    HEIGHT  = 6
    KNOB_R  = 10

    def __init__(self, x, y, width, label, min_val, max_val, initial, is_int=False, font=None, small_font=None):
        self.x        = x
        self.y        = y
        self.width    = width
        self.label    = label
        self.min_val  = min_val
        self.max_val  = max_val
        self.value    = float(initial)
        self.is_int   = is_int
        self.font     = font
        self.small_font = small_font
        self.dragging = False

        self.track_rect = pygame.Rect(x, y + 22, width, self.HEIGHT)

    @property
    def display_value(self):
        if self.is_int:
            return int(self.value)
        return round(self.value, 2)

    def _knob_x(self):
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        return int(self.x + ratio * self.width)

    def draw(self, surface):
        # Etiqueta
        lbl = self.font.render(f"{self.label}: {self.display_value}", True, TEXT_LIGHT)
        surface.blit(lbl, (self.x, self.y))

        # Track (fondo)
        pygame.draw.rect(surface, BG_CARD, self.track_rect, border_radius=3)
        pygame.draw.rect(surface, BORDER, self.track_rect, 1, border_radius=3)

        # Relleno activo
        kx = self._knob_x()
        filled = pygame.Rect(self.x, self.y + 22, kx - self.x, self.HEIGHT)
        pygame.draw.rect(surface, ACCENT, filled, border_radius=3)

        # Knob
        pygame.draw.circle(surface, ACCENT_HOVER, (kx, self.y + 22 + self.HEIGHT // 2), self.KNOB_R)
        pygame.draw.circle(surface, ACCENT_DARK,  (kx, self.y + 22 + self.HEIGHT // 2), self.KNOB_R, 2)

    def handle_event(self, event):
        knob_center = (self._knob_x(), self.y + 22 + self.HEIGHT // 2)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            dx = event.pos[0] - knob_center[0]
            dy = event.pos[1] - knob_center[1]
            if dx * dx + dy * dy <= (self.KNOB_R + 4) ** 2:
                self.dragging = True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

        if event.type == pygame.MOUSEMOTION and self.dragging:
            rel = (event.pos[0] - self.x) / self.width
            rel = max(0.0, min(1.0, rel))
            self.value = self.min_val + rel * (self.max_val - self.min_val)
            if self.is_int:
                self.value = round(self.value)
