import pygame
from core.scenes.scene import Scene
from core.scenes.widgets import Button
from core.save_manager import SaveManager
from settings import BG
from systems import assets


class SavesScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.saves = []
        self.buttons = []
        self._reload_saves()

    def _reload_saves(self):
        self.saves = SaveManager.load_all()
        self._build_ui()

    def _build_ui(self):
        self.buttons.clear()
        w, h = self.app.logical_size

        self.buttons.append(Button(
            ((w - 300) // 2, 100, 300, 60),
            "Создать новое сохранение", self._create_new, font_size=24
        ))

        y = 200
        for save in self.saves:
            # Формат: Имя | Сложность | Прогресс
            label = f"{save.hero_name} | {save.difficulty} | {int(save.progress)}%"
            self.buttons.append(Button(
                (150, y, 600, 60), label,
                lambda s=save: self._load_game(s), font_size=20
            ))
            self.buttons.append(Button(
                (780, y, 60, 60), "X", lambda s=save: self._delete(s), font_size=24
            ))
            y += 70

        self.buttons.append(Button(
            ((w - 200) // 2, h - 80, 200, 50), "Назад", self._back, font_size=24
        ))

    def _create_new(self):
        from core.scenes.mode_select import ModeSelectScene
        self.app.scenes.switch_to(ModeSelectScene(self.app))

    def _delete(self, save):
        SaveManager.delete_save(save.slot_id)
        self._reload_saves()

    def _load_game(self, save):
        from core.run_state import RunState
        from core.scenes.game import GameScene

        self.app.run_state = RunState(
            save_id=save.slot_id,
            hero_id=save.hero_id,
            hero_name=save.hero_name,
            seed=save.seed,
            tutorial_completed=save.tutorial_completed
        )
        self.app.scenes.switch_to(GameScene(self.app, 0))

    def _back(self):
        from core.scenes.menu import MenuScene
        self.app.scenes.switch_to(MenuScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.QUIT: self.app.quit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._back()
            return
        for b in self.buttons: b.handle_event(event)

    def draw(self, surface):
        surface.fill(BG)
        w, _ = self.app.logical_size
        font = assets.font(48)
        title = font.render("Сохранения", True, (240, 220, 120))

        surface.blit(title, title.get_rect(center=(w // 2, 50)))

        for b in self.buttons: b.draw(surface)