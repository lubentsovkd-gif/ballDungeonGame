# Меню сохранений. Пока пустое — заглушка на будущее.

import pygame

from core.scenes.scene import Scene
from core.scenes.widgets import Button
from settings import BG
from systems import assets


class SavesScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        w, h = app.logical_size
        self.buttons = [
            Button(
                ((w - 200) // 2, h - 120, 200, 56),
                "Назад", self._back, font_size=24,
            )
        ]

    def _back(self):
        from core.scenes.menu import MenuScene
        self.app.scenes.switch_to(MenuScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.app.quit()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._back()
            return
        for b in self.buttons:
            b.handle_event(event)

    def draw(self, surface):
        surface.fill(BG)
        w, h = self.app.logical_size

        font = assets.font(48)
        title = font.render("Сохранения", True, (240, 220, 120))
        surface.blit(title, title.get_rect(center=(w // 2, 100)))

        font2 = assets.font(24)
        empty = font2.render("Пока пусто", True, (150, 150, 150))
        surface.blit(empty, empty.get_rect(center=(w // 2, h // 2)))

        for b in self.buttons:
            b.draw(surface)