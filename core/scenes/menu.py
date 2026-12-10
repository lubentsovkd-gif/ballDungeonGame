# Главное меню: три кнопки.

import pygame

from core.scenes.scene import Scene
from core.scenes.widgets import Button
from settings import BG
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

        # Если есть хоть одно сохранение, открываем меню сохранений.
        # Глобальный туториал можно оставить для первого запуска.
        saves = SaveManager.load_all()
        if saves or self.app.tutorial_completed:
            self.app.scenes.switch_to(SavesScene(self.app))
            return

        # Запуск обучающего забега без сохранения (или создание временного)
        self.app.run_state = RunState()
        self.app.scenes.switch_to(GameScene(self.app, 0))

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
        title = font.render("ballDungeon", True, (240, 220, 120))
        surface.blit(title, title.get_rect(center=(w // 2, 200)))

        for b in self.buttons:
            b.draw(surface)