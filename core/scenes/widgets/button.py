# Простая прямоугольная кнопка. is_active — callable, который сцена
# вешает на «эта кнопка сейчас выбрана» (для radio-like выбора).
# Если is_active не задан, кнопка работает как action-кнопка.

import pygame

from systems import assets


class Button:
    def __init__(self, rect, label, on_click, is_active=None, font_size=28):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.on_click = on_click
        self.is_active = is_active or (lambda: False)
        self.font_size = font_size
        self.hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()

    def draw(self, surface):
        if self.is_active():
            bg = (120, 100, 160)
            border = (220, 200, 140)
        elif self.hovered:
            bg = (90, 80, 120)
            border = (170, 160, 190)
        else:
            bg = (60, 52, 78)
            border = (140, 130, 160)

        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=8)

        font = assets.font(self.font_size)
        text = font.render(self.label, True, (240, 240, 240))
        surface.blit(text, text.get_rect(center=self.rect.center))