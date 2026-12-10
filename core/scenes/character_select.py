import pygame

from core.config import DIFFICULTIES, HERO_PORTRAIT_PATHS, MAX_SEED_LEN
from core.scenes.scene import Scene
from core.scenes.widgets import Button
from entities.heroes import AVAILABLE_HEROES
from settings import (
    BG,
    UI_ACCENT, UI_TEXT_PRIMARY, UI_TEXT_SECONDARY,
    UI_TEXT_HINT, UI_TEXT_HINT_ACTIVE, UI_TEXT_DISABLED,
    UI_TEXT_MUTED, UI_PANEL_BG, UI_PANEL_BORDER,
    FONT_TITLE, FONT_HERO_NAME, FONT_BODY, FONT_HINT,
    FONT_ARROW_LG, FONT_ARROW_SM, FONT_BUTTON_LG, FONT_BUTTON_SM,
    UI_TITLE_Y,
)
from systems import assets
from systems.rng import RNG


class CharacterSelectScene(Scene):
    # --- размеры и якоря вёрстки (локальны для сцены) ---
    PORTRAIT_BOX = (200, 200)
    PORTRAIT_CY  = 175

    HERO_ARROW_Y = 145
    HERO_NAME_Y  = 295
    DIFF_ARROW_Y = 335
    DIFF_TEXT_Y  = 360
    SEED_Y       = 405
    HINT_Y       = 440
    START_Y      = 475

    def __init__(self, app, mode="normal", save=None):
        super().__init__(app)
        self.mode = mode
        self.save = save
        self._image_cache = {}

        self.hero_idx = 0
        self.diff_idx = 1
        self.seed_input = ""
        self.seed_focused = False

        if save is not None:
            self.mode = save.mode
            for i, (hid, _, _) in enumerate(AVAILABLE_HEROES):
                if hid == save.hero_id:
                    self.hero_idx = i
                    break
            if save.difficulty in DIFFICULTIES:
                self.diff_idx = DIFFICULTIES.index(save.difficulty)
            self.seed_input = str(save.seed)

        self.buttons = []
        self._build_ui()

    # ---------- загрузка/масштабирование портретов ----------

    def _load_raw_texture(self, path):
        """Пробуем несколько имён метода в systems.assets — до тех пор,
        пока не зафиксируем публичный API загрузчика."""
        for name in ("texture", "image", "load_image", "load_texture"):
            method = getattr(assets, name, None)
            if method is None:
                continue
            try:
                result = method(path)
                if result is not None:
                    return result
            except Exception:
                continue
        return None

    def _load_portrait(self, hero_id: str, unlocked: bool):
        cache_key = (hero_id, unlocked)
        if cache_key in self._image_cache:
            return self._image_cache[cache_key]

        raw = None
        for template in HERO_PORTRAIT_PATHS:
            raw = self._load_raw_texture(template.format(hero_id=hero_id))
            if raw is not None:
                break

        if raw is None:
            self._image_cache[cache_key] = None
            return None

        bw, bh = self.PORTRAIT_BOX
        ow, oh = raw.get_size()
        if ow == 0 or oh == 0:
            self._image_cache[cache_key] = None
            return None

        scale = min(bw / ow, bh / oh)
        nw = max(1, int(ow * scale))
        nh = max(1, int(oh * scale))
        scaled = pygame.transform.smoothscale(raw, (nw, nh))

        if not unlocked:
            scaled = self._make_silhouette(scaled)

        self._image_cache[cache_key] = scaled
        return scaled

    @staticmethod
    def _make_silhouette(surface: pygame.Surface,
                         tint=(0, 0, 0)) -> pygame.Surface:
        silhouette = surface.copy()
        silhouette.fill(tint, special_flags=pygame.BLEND_RGB_MULT)
        return silhouette

    # ---------- UI ----------

    def _build_ui(self):
        self.buttons.clear()
        w, h = self.app.logical_size

        # Герой: < > вокруг портрета
        self.buttons.append(Button(
            (100, self.HERO_ARROW_Y, 60, 60), "<",
            self._prev_hero, font_size=FONT_ARROW_LG,
        ))
        self.buttons.append(Button(
            (w - 160, self.HERO_ARROW_Y, 60, 60), ">",
            self._next_hero, font_size=FONT_ARROW_LG,
        ))

        # Сложность: < > по бокам от текста
        arrow_w, arrow_h = 50, 50
        self.buttons.append(Button(
            (w // 2 - 220, self.DIFF_ARROW_Y, arrow_w, arrow_h), "<",
            self._prev_diff, font_size=FONT_ARROW_SM,
        ))
        self.buttons.append(Button(
            (w // 2 + 170, self.DIFF_ARROW_Y, arrow_w, arrow_h), ">",
            self._next_diff, font_size=FONT_ARROW_SM,
        ))

        self.buttons.append(Button(
            (w // 2 - 150, self.START_Y, 300, 60), "Начать",
            self._start, font_size=FONT_BUTTON_LG,
        ))
        self.buttons.append(Button(
            ((w - 200) // 2, h - 80, 200, 50), "Назад",
            self._back, font_size=FONT_BUTTON_SM,
        ))

    # ---------- навигация ----------

    def _prev_hero(self):
        self.hero_idx = (self.hero_idx - 1) % len(AVAILABLE_HEROES)

    def _next_hero(self):
        self.hero_idx = (self.hero_idx + 1) % len(AVAILABLE_HEROES)

    def _prev_diff(self):
        self.diff_idx = (self.diff_idx - 1) % len(DIFFICULTIES)

    def _next_diff(self):
        self.diff_idx = (self.diff_idx + 1) % len(DIFFICULTIES)

    # ---------- старт/выход ----------

    def _parse_seed(self) -> int:
        if self.seed_input.strip():
            try:
                value = int(self.seed_input)
                if value > 0:
                    return value
            except ValueError:
                pass
        return RNG().seed

    def _start(self):
        hero_id, _, unlocked = AVAILABLE_HEROES[self.hero_idx]
        if not unlocked:
            return

        from core.save_manager import SaveManager
        from core.run_state import RunState
        from core.scenes.game import GameScene

        rng = RNG(seed=self._parse_seed())
        hero_name = rng.generate_hero_name(hero_id)
        difficulty = DIFFICULTIES[self.diff_idx]

        if self.save is not None:
            self.save.hero_id = hero_id
            self.save.hero_name = hero_name
            self.save.seed = rng.seed
            self.save.difficulty = difficulty
            SaveManager.update_save(self.save)
            meta = self.save
        else:
            meta = SaveManager.create_save(hero_id, hero_name, rng.seed, self.mode, difficulty)

        self.app.run_state = RunState(
            save_id=meta.slot_id,
            hero_id=meta.hero_id,
            hero_name=meta.hero_name,
            seed=meta.seed,
            tutorial_completed=meta.tutorial_completed,
        )
        self.app.scenes.switch_to(GameScene(self.app, endless=True))

    def _back(self):
        if self.save is not None:
            from core.scenes.saves import SavesScene
            self.app.scenes.switch_to(SavesScene(self.app))
        else:
            from core.scenes.mode_select import ModeSelectScene
            self.app.scenes.switch_to(ModeSelectScene(self.app))

    # ---------- ввод ----------

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.app.quit()
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._back(); return
            if event.key == pygame.K_BACKSPACE:
                self.seed_input = self.seed_input[:-1]; return
            if event.key == pygame.K_TAB:
                self.seed_focused = not self.seed_focused; return
            if event.key == pygame.K_RETURN:
                self._start(); return
            if event.key == pygame.K_LEFT:
                self._prev_hero(); return
            if event.key == pygame.K_RIGHT:
                self._next_hero(); return
            if event.key == pygame.K_UP:
                self._prev_diff(); return
            if event.key == pygame.K_DOWN:
                self._next_diff(); return
            if self.seed_focused and event.unicode.isdigit() \
                    and len(self.seed_input) < MAX_SEED_LEN:
                self.seed_input += event.unicode
                return

        for b in self.buttons:
            b.handle_event(event)

    # ---------- отрисовка ----------

    def draw(self, surface):
        surface.fill(BG)
        w, _ = self.app.logical_size

        # Заголовок
        title = assets.font(FONT_TITLE).render(
            "Выбор персонажа", True, UI_ACCENT,
        )
        surface.blit(title, title.get_rect(center=(w // 2, UI_TITLE_Y)))

        hero_id, name, unlocked = AVAILABLE_HEROES[self.hero_idx]

        # Портрет / плейсхолдер
        portrait = self._load_portrait(hero_id, unlocked)
        if portrait is not None:
            surface.blit(
                portrait,
                portrait.get_rect(center=(w // 2, self.PORTRAIT_CY)),
            )
        else:
            box = pygame.Rect(0, 0, *self.PORTRAIT_BOX)
            box.center = (w // 2, self.PORTRAIT_CY)
            pygame.draw.rect(surface, UI_PANEL_BG, box, border_radius=12)
            pygame.draw.rect(surface, UI_PANEL_BORDER, box,
                             width=2, border_radius=12)
            ph = assets.font(FONT_HINT).render(
                "нет изображения", True, UI_TEXT_MUTED,
            )
            surface.blit(ph, ph.get_rect(center=box.center))

        # Имя героя
        name_col = UI_ACCENT if unlocked else UI_TEXT_DISABLED
        name_surf = assets.font(FONT_HERO_NAME).render(name, True, name_col)
        surface.blit(
            name_surf,
            name_surf.get_rect(center=(w // 2, self.HERO_NAME_Y)),
        )

        # Сложность
        diff_surf = assets.font(FONT_BODY).render(
            f"Сложность: {DIFFICULTIES[self.diff_idx]}",
            True, UI_TEXT_SECONDARY,
        )
        surface.blit(
            diff_surf,
            diff_surf.get_rect(center=(w // 2, self.DIFF_TEXT_Y)),
        )

        # Сид
        caret = "_" if self.seed_focused else ""
        shown = self.seed_input if self.seed_input else "—"
        seed_label = assets.font(FONT_BODY).render(
            f"Сид: {shown}{caret}", True, UI_TEXT_PRIMARY,
        )
        surface.blit(
            seed_label,
            seed_label.get_rect(center=(w // 2, self.SEED_Y)),
        )

        # Подсказка — текст и цвет зависят от фокуса
        if self.seed_focused:
            hint_text, hint_col = "Введите сид и нажмите Tab", UI_TEXT_HINT_ACTIVE
        else:
            hint_text, hint_col = "Нажмите Tab для ввода сида", UI_TEXT_HINT
        hint = assets.font(FONT_HINT).render(hint_text, True, hint_col)
        surface.blit(hint, hint.get_rect(center=(w // 2, self.HINT_Y)))

        for b in self.buttons:
            b.draw(surface)