# Верхний уровень: владеет display, clock, scene manager.
# Игра рисуется в logical_surface фиксированного размера, потом
# масштабируется в окно с сохранением пропорций (letterbox).
# Все сцены работают с логическими координатами и получают мышь
# уже переведённой из координат окна.

import pygame

from core.display import DisplayMode, DEFAULT_WINDOW_SIZE
from core.preferences import Preferences
from core.run_state import RunState
from settings import LOGICAL_W, LOGICAL_H, FPS, FPS_MIN, FPS_MAX, BG
from systems import assets
from core.bindings import KeyBindings

class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("ballDungeon")

        self.logical_size = (LOGICAL_W, LOGICAL_H)
        self.logical_surface = pygame.Surface(self.logical_size)

        self.prefs = Preferences()
        self.display_mode = self.prefs.display_mode
        self.window_size = self.prefs.window_size
        self.fps = self.prefs.fps
        self.bindings = KeyBindings.from_dict(self.prefs.bindings)

        self.apply_display()
        self.run_state = RunState()
        self.tutorial_completed = self.prefs.tutorial_completed

        self.clock = pygame.time.Clock()
        self.running = True

        # Импорт здесь, чтобы не создавать циклическую зависимость:
        # menu.py импортирует сцены, которые импортируют app.
        from core.scenes.scene_manager import SceneManager
        from core.scenes.menu import MenuScene
        self.scenes = SceneManager(self)
        self.scenes.switch_to(MenuScene(self))

    def set_binding(self, action, key):
        """Переназначить клавишу действия и сохранить настройки."""
        self.bindings.set(action, key)
        self.prefs.bindings = self.bindings.to_dict()
        self.prefs.save()

    # --- дисплей ---

    def apply_display(self, mode=None, size=None):
        if mode is not None:
            self.display_mode = mode
        if size is not None:
            self.window_size = size

        # Синхронизируем prefs с App — save() читает именно prefs.
        self.prefs.display_mode = self.display_mode
        self.prefs.window_size = self.window_size

        if self.display_mode == DisplayMode.FULLSCREEN:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        elif self.display_mode == DisplayMode.BORDERLESS:
            info = pygame.display.Info()
            self.screen = pygame.display.set_mode(
                (info.current_w, info.current_h), pygame.NOFRAME
            )
        else:
            self.screen = pygame.display.set_mode(self.window_size)

        assets.clear_cache()
        self._compute_viewport()

        self.prefs.save()

    def set_fps(self, value):
        self.fps = max(FPS_MIN, min(FPS_MAX, int(value)))
        self.prefs.fps = self.fps
        self.prefs.save()

        self.prefs.save()

    def _compute_viewport(self):
        """Прямоугольник внутри окна, куда вписывается логическое
        разрешение с сохранением пропорций. Всё остальное — чёрные полосы."""
        sw, sh = self.screen.get_size()
        lw, lh = self.logical_size
        scale = min(sw / lw, sh / lh)
        vw, vh = int(lw * scale), int(lh * scale)
        vx, vy = (sw - vw) // 2, (sh - vh) // 2
        self.viewport = pygame.Rect(vx, vy, vw, vh)

    def screen_to_logical(self, pos):
        """Координаты окна → логические координаты сцены."""
        x, y = pos
        lx = (x - self.viewport.x) * self.logical_size[0] / self.viewport.width
        ly = (y - self.viewport.y) * self.logical_size[1] / self.viewport.height
        return (int(lx), int(ly))

    # --- цикл ---

    def run(self):
        while self.running:
            # Важно: tick берёт текущее значение fps — смена в настройках
            # действует со следующего кадра.
            dt = self.clock.tick(self.fps) / 1000.0

            events = [self._translate_event(e) for e in pygame.event.get()]
            self.scenes.handle_events(events)
            self.scenes.update(dt)
            self.scenes.draw(self.logical_surface)
            self._present()

        pygame.quit()

    def quit(self):
        self.running = False

    def _translate_event(self, event):
        """Мышь переводим в логические координаты, чтобы сцены не знали
        про масштаб и letterbox."""
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            return pygame.event.Event(event.type, {
                "pos": self.screen_to_logical(event.pos),
                "button": event.button,
            })
        if event.type == pygame.MOUSEMOTION:
            return pygame.event.Event(event.type, {
                "pos": self.screen_to_logical(event.pos),
                "rel": event.rel,
                "buttons": event.buttons,
            })
        return event

    def _present(self):
        """Масштабируем логический кадр в окно."""
        self.screen.fill((0, 0, 0))   # letterbox-полосы
        if self.viewport.size == self.logical_size:
            self.screen.blit(self.logical_surface, self.viewport.topleft)
        else:
            # nearest-neighbor: для пиксель-арта правильнее smoothscale
            scaled = pygame.transform.scale(self.logical_surface, self.viewport.size)
            self.screen.blit(scaled, self.viewport.topleft)
        pygame.display.flip()

    def complete_tutorial(self):
        if self.tutorial_completed:
            return
        self.tutorial_completed = True
        self.prefs.tutorial_completed = True
        self.prefs.save()
