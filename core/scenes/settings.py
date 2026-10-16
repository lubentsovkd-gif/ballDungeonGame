# Настройки: режим дисплея, размер окна, ограничитель кадров.
# Все изменения применяются сразу.

import pygame

from core.display import DisplayMode, WINDOW_SIZES
from core.scenes.scene import Scene
from core.scenes.widgets import Button
from settings import (
    BG, FPS_MIN, FPS_MAX, FPS_STEP,
)
from systems import assets


class SettingsScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.buttons = []
        self._build_buttons()

    def _build_buttons(self):
        w, h = self.app.logical_size
        bw, bh = 160, 52
        gap = 14

        # --- режим дисплея ---
        modes = [
            (DisplayMode.WINDOWED,   "В окне"),
            (DisplayMode.BORDERLESS, "Без рамки"),
            (DisplayMode.FULLSCREEN, "Полный экран"),
        ]
        total_w = len(modes) * bw + (len(modes) - 1) * gap
        x = (w - total_w) // 2
        y = 260
        for mode, label in modes:
            self.buttons.append(Button(
                (x, y, bw, bh), label,
                on_click=lambda m=mode: self._set_mode(m),
                is_active=lambda m=mode: self.app.display_mode == m,
                font_size=22,
            ))
            x += bw + gap

        # --- размер окна ---
        total_w = len(WINDOW_SIZES) * bw + (len(WINDOW_SIZES) - 1) * gap
        x = (w - total_w) // 2
        y = 400
        for size in WINDOW_SIZES:
            label = f"{size[0]}x{size[1]}"
            self.buttons.append(Button(
                (x, y, bw, bh), label,
                on_click=lambda s=size: self._set_size(s),
                is_active=lambda s=size: self.app.window_size == s,
                font_size=20,
            ))
            x += bw + gap

        # --- ограничитель кадров ---
        # Три элемента в ряд: [-10] [значение] [+10].
        # Значение не кнопка — его рисуем текстом в draw().
        fbw, fbh = 70, 52
        fgap = 12
        fcx = w // 2
        fy = 540
        self._fps_value_rect = pygame.Rect(
            fcx - 60, fy, 120, fbh
        )
        self.buttons.append(Button(
            (fcx - 60 - fgap - fbw, fy, fbw, fbh), "−10",
            on_click=lambda: self.app.set_fps(self.app.fps - FPS_STEP),
            font_size=24,
        ))
        self.buttons.append(Button(
            (fcx + 60 + fgap, fy, fbw, fbh), "+10",
            on_click=lambda: self.app.set_fps(self.app.fps + FPS_STEP),
            font_size=24,
        ))

        # --- назад ---
        back_w, back_h = 200, 60
        self.buttons.append(Button(
            ((w - back_w) // 2, h - 120, back_w, back_h),
            "Назад", self._back, font_size=26,
        ))

    def _set_mode(self, mode):
        self.app.apply_display(mode=mode)

    def _set_size(self, size):
        self.app.apply_display(size=size)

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

        w, _ = self.app.logical_size
        font = assets.font(44)
        title = font.render("Настройки", True, (240, 220, 120))
        surface.blit(title, title.get_rect(center=(w // 2, 120)))

        font_label = assets.font(24)
        mode_label = font_label.render("Режим окна", True, (200, 200, 200))
        surface.blit(mode_label, mode_label.get_rect(center=(w // 2, 220)))

        size_label = font_label.render("Размер окна", True, (200, 200, 200))
        surface.blit(size_label, size_label.get_rect(center=(w // 2, 360)))

        fps_label = font_label.render("Ограничитель кадров", True, (200, 200, 200))
        surface.blit(fps_label, fps_label.get_rect(center=(w // 2, 500)))

        # Текущее значение FPS — не кнопка, а «плашка» по центру.
        # Рисуется фоном, чтобы визуально вписаться в ряд кнопок.
        pygame.draw.rect(surface, (45, 40, 60), self._fps_value_rect,
                         border_radius=8)
        pygame.draw.rect(surface, (140, 130, 160), self._fps_value_rect,
                         width=2, border_radius=8)

        fps_font = assets.font(28)
        fps_text = fps_font.render(str(self.app.fps), True, (240, 220, 120))
        surface.blit(fps_text, fps_text.get_rect(center=self._fps_value_rect.center))

        for b in self.buttons:
            b.draw(surface)