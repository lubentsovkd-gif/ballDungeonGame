import pygame
from core.scenes.scene import Scene
from core.scenes.widgets import Button
from core.config import DIFFICULTIES
from entities.heroes import AVAILABLE_HEROES
from settings import BG
from systems import assets
from systems.rng import RNG


class CharacterSelectScene(Scene):
    def __init__(self, app, mode="normal"):
        super().__init__(app)
        self.mode = mode
        self.hero_idx = 0
        self.diff_idx = 1
        self.buttons = []
        self._build_ui()

    def _build_ui(self):
        self.buttons.clear()
        w, h = self.app.logical_size
        self.buttons.append(Button((100, 350, 60, 60), "<", self._prev_hero, font_size=36))
        self.buttons.append(Button((w - 160, 350, 60, 60), ">", self._next_hero, font_size=36))
        self.buttons.append(Button((w // 2 - 150, 600, 300, 60), "Начать", self._start, font_size=28))
        self.buttons.append(Button(((w - 200) // 2, h - 80, 200, 50), "Назад", self._back, font_size=24))

    def _prev_hero(self):
        self.hero_idx = (self.hero_idx - 1) % len(AVAILABLE_HEROES)

    def _next_hero(self):
        self.hero_idx = (self.hero_idx + 1) % len(AVAILABLE_HEROES)

    def _start(self):
        hero_id, _, unlocked = AVAILABLE_HEROES[self.hero_idx]
        if not unlocked: return

        from core.save_manager import SaveManager
        from core.run_state import RunState
        from core.scenes.game import GameScene

        # 1. Создаём RNG (генерирует сид)
        rng = RNG()

        # 2. Генерируем имя
        hero_name = rng.generate_hero_name(hero_id)

        # 3. Создаём сейв
        difficulty = DIFFICULTIES[self.diff_idx]
        meta = SaveManager.create_save(hero_id, hero_name, rng.seed, self.mode, difficulty)

        # 4. Инициализируем RunState
        self.app.run_state = RunState(
            save_id=meta.slot_id,
            hero_id=meta.hero_id,
            hero_name=meta.hero_name,
            seed=meta.seed,
            tutorial_completed=meta.tutorial_completed
        )

        self.app.scenes.switch_to(GameScene(self.app, 0))

    def _back(self):
        from core.scenes.mode_select import ModeSelectScene
        self.app.scenes.switch_to(ModeSelectScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.QUIT: self.app.quit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self._back(); return
            if event.key == pygame.K_LEFT:
                self._prev_hero()
            elif event.key == pygame.K_RIGHT:
                self._next_hero()
            elif event.key == pygame.K_UP:
                self.diff_idx = max(0, self.diff_idx - 1)
            elif event.key == pygame.K_DOWN:
                self.diff_idx = min(len(DIFFICULTIES) - 1, self.diff_idx + 1)
        for b in self.buttons: b.handle_event(event)

    def draw(self, surface):
        surface.fill(BG)
        w, _ = self.app.logical_size

        font_title = assets.font(48)
        title = font_title.render("Выбор персонажа", True, (240, 220, 120))
        surface.blit(title, title.get_rect(center=(w // 2, 50)))  # Центрировано

        hero_id, name, unlocked = AVAILABLE_HEROES[self.hero_idx]
        col = (240, 220, 120) if unlocked else (100, 100, 100)

        font_name = assets.font(36)
        name_surf = font_name.render(name, True, col)
        surface.blit(name_surf, name_surf.get_rect(center=(w // 2, 250)))  # Центрировано

        font_diff = assets.font(24)
        diff_str = f"Сложность: {DIFFICULTIES[self.diff_idx]} (↑/↓)"
        diff_surf = font_diff.render(diff_str, True, (200, 200, 200))
        surface.blit(diff_surf, diff_surf.get_rect(center=(w // 2, 550)))  # Центрировано

        for b in self.buttons: b.draw(surface)