# Подтверждение выхода. Возврат — в главное меню.

import pygame

from core.scenes.scene import Scene
from core.scenes.widgets import Button
from settings import BG
from systems import assets


class ConfirmExitScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        w, h = app.logical_size
        bw, bh = 180, 60
        gap = 30
        cy = h // 2 + 20

        self.buttons = [
            Button((w // 2 - bw - gap // 2, cy, bw, bh),
                   "Выйти", self._yes, font_size=26),
            Button((w // 2 + gap // 2, cy, bw, bh),
                   "Отмена", self._no, font_size=26),
        ]

    def _yes(self):
        self.app.quit()

    def _no(self):
        from core.scenes.menu import MenuScene
        self.app.scenes.switch_to(MenuScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.app.quit()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._no()
            return
        for b in self.buttons:
            b.handle_event(event)

    def draw(self, surface):
        surface.fill(BG)

        w, h = self.app.logical_size
        font = assets.font(36)
        line1 = font.render("Точно выйти?", True, (240, 240, 240))
        surface.blit(line1, line1.get_rect(center=(w // 2, h // 2 - 80)))

        for b in self.buttons:
            b.draw(surface)