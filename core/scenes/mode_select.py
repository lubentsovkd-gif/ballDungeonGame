import pygame
from core.scenes.scene import Scene
from core.scenes.widgets import Button
from settings import BG
from systems import assets


class ModeSelectScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        w, h = app.logical_size

        self.buttons = [
            Button(((w - 300) // 2, 200, 300, 60), "Обычный", self._select_normal, font_size=28),
            Button(((w - 300) // 2, 300, 300, 60), "Испытания", self._locked, font_size=28),
            Button(((w - 300) // 2, 400, 300, 60), "Бесконечный", self._locked, font_size=28),
            Button(((w - 200) // 2, h - 80, 200, 50), "Назад", self._back, font_size=24)
        ]

    def _select_normal(self):
        from core.scenes.character_select import CharacterSelectScene
        self.app.scenes.switch_to(CharacterSelectScene(self.app, mode="normal"))

    def _locked(self):
        pass

    def _back(self):
        from core.scenes.saves import SavesScene
        self.app.scenes.switch_to(SavesScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.QUIT: self.app.quit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._back();
            return
        for b in self.buttons: b.handle_event(event)

    def draw(self, surface):
        surface.fill(BG)
        w, _ = self.app.logical_size
        font = assets.font(48)
        surface.blit(font.render("Режим игры", True, (240, 220, 120)), (w // 2 - 140, 100))
        for b in self.buttons: b.draw(surface)