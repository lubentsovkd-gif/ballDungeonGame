# Главное меню: три кнопки.

import pygame

from core.scenes.scene import Scene
from core.scenes.widgets import Button
from settings import BG, UI_ACCENT
from systems import assets
from core.run_state import RunState
from core.scenes.game import GameScene
from core.scenes.saves import SavesScene


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        w, h = self.app.logical_size

        bw, bh = 240, 60
        gap = 20
        cx = w // 2
        cy = h // 2

        self.buttons = [
            Button((cx - bw // 2, cy - bh - gap, bw, bh),
                   "Играть", self._play),
            Button((cx - bw // 2, cy, bw, bh),
                   "Настройки", self._settings),
            Button((cx - bw // 2, cy + bh + gap, bw, bh),
                   "Выход", self._exit),
        ]

    def _play(self):
        from core.scenes.saves import SavesScene
        from core.run_state import RunState
        from core.scenes.game import GameScene
        from core.save_manager import SaveManager

        saves = SaveManager.load_all()

        # Если туториал ещё не пройден и нет сохранений — запускаем обучение.
        if not self.app.tutorial_completed and not saves:
            self.app.run_state = RunState()  # временный, без save_id
            self.app.scenes.switch_to(GameScene(self.app, level_index=0))
            return

        # Во всех остальных случаях — экран сохранений.
        self.app.scenes.switch_to(SavesScene(self.app))

    def _settings(self):
        from core.scenes.settings import SettingsScene
        self.app.scenes.switch_to(SettingsScene(self.app))

    def _exit(self):
        from core.scenes.confirm_exit import ConfirmExitScene
        self.app.scenes.switch_to(ConfirmExitScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.app.quit()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.quit()
            return
        for b in self.buttons:
            b.handle_event(event)

    def draw(self, surface):
        surface.fill(BG)

        w, _ = self.app.logical_size
        font = assets.font(56)
        title = font.render("ballDungeon", True, UI_ACCENT)
        surface.blit(title, title.get_rect(center=(w // 2, 200)))

        for b in self.buttons:
            b.draw(surface)