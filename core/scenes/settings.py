# Настройки: режим дисплея, размер окна, ограничитель кадров,
# управление. Все изменения применяются сразу.
#
# Контент скроллится (Scroll). Заголовок сверху и кнопка «Назад»
# снизу — фиксированы, они не участвуют в скролле.

import pygame

from core.bindings import ACTIONS
from core.display import DisplayMode, WINDOW_SIZES
from core.scenes.scene import Scene
from core.scenes.widgets import Button, Scroll
from settings import BG, FPS_STEP, UI_ACCENT
from systems import assets


SCROLL_VIEW_TOP = 100      # верхняя граница области скролла
SCROLL_VIEW_BOTTOM = 100   # отступ от низа экрана (под кнопку Назад)
CONTENT_PADDING = 20


class SettingsScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.buttons = []
        self._binding_buttons = {}
        self._awaiting_action = None

        w, h = self.app.logical_size

        # Область скролла.
        viewport = pygame.Rect(
            0, SCROLL_VIEW_TOP,
            w, h - SCROLL_VIEW_TOP - SCROLL_VIEW_BOTTOM,
        )

        # Строим контент в виртуальных координатах. Виртуальный y=0
        # соответствует верхней границе viewport. content_height
        # вычисляется из последней позиции — см. _build_buttons.
        self._build_buttons()
        content_bottom = max(
            (b.rect.bottom for b in self.buttons), default=0,
        )
        content_height = content_bottom + CONTENT_PADDING

        self.scroll = Scroll(viewport, content_height)

        # Фикс-кнопка «Назад» — вне области скролла.
        bw, bh = 200, 56
        self._back_button = Button(
            ((w - bw) // 2, h - bh - 20, bw, bh),
            "Назад", self._back, font_size=24,
        )

    def _build_buttons(self):
        # Все координаты — виртуальные, начинаются от 0. При отрисовке
        # смещаются на -scroll.offset_y и обрезаются по viewport.
        w, h = self.app.logical_size
        bw, bh = 160, 48
        gap = 12

        # --- Режим окна ---
        modes = [
            (DisplayMode.WINDOWED,   "В окне"),
            (DisplayMode.BORDERLESS, "Без рамки"),
            (DisplayMode.FULLSCREEN, "Полный экран"),
        ]
        self._section_title_y = {}
        self._section_title_y["mode"] = 20

        total_w = len(modes) * bw + (len(modes) - 1) * gap
        x = (w - total_w) // 2
        y = 56
        for mode, label in modes:
            self.buttons.append(Button(
                (x, y, bw, bh), label,
                on_click=lambda m=mode: self._set_mode(m),
                is_active=lambda m=mode: self.app.display_mode == m,
                font_size=20,
            ))
            x += bw + gap

        # --- Размер окна ---
        self._section_title_y["size"] = y + bh + 40
        total_w = len(WINDOW_SIZES) * bw + (len(WINDOW_SIZES) - 1) * gap
        x = (w - total_w) // 2
        y = self._section_title_y["size"] + 36
        for size in WINDOW_SIZES:
            label = f"{size[0]}x{size[1]}"
            self.buttons.append(Button(
                (x, y, bw, bh), label,
                on_click=lambda s=size: self._set_size(s),
                is_active=lambda s=size: self.app.window_size == s,
                font_size=18,
            ))
            x += bw + gap

        # --- Ограничитель кадров ---
        self._section_title_y["fps"] = y + bh + 40
        fbw, fbh = 70, 48
        fgap = 12
        fcx = w // 2
        fy = self._section_title_y["fps"] + 36
        self._fps_value_rect = pygame.Rect(fcx - 60, fy, 120, fbh)
        self.buttons.append(Button(
            (fcx - 60 - fgap - fbw, fy, fbw, fbh), "−10",
            on_click=lambda: self.app.set_fps(self.app.fps - FPS_STEP),
            font_size=22,
        ))
        self.buttons.append(Button(
            (fcx + 60 + fgap, fy, fbw, fbh), "+10",
            on_click=lambda: self.app.set_fps(self.app.fps + FPS_STEP),
            font_size=22,
        ))

        # --- Управление ---
        self._section_title_y["bindings"] = fy + fbh + 40
        binding_w, binding_h = 400, 42
        binding_gap = 8
        bx = (w - binding_w) // 2
        by = self._section_title_y["bindings"] + 36
        for action, (_, label) in ACTIONS.items():
            btn = Button(
                (bx, by, binding_w, binding_h),
                self._binding_label(action, label),
                on_click=lambda a=action: self._start_rebind(a),
                font_size=18,
            )
            self._binding_buttons[action] = (btn, label)
            self.buttons.append(btn)
            by += binding_h + binding_gap

        # --- Туториал ---
        if self.app.tutorial_completed:
            self._section_title_y["tutorial"] = by + 20
            tutorial_y = self._section_title_y["tutorial"] + 36
            self.buttons.append(Button(
                ((w - 260) // 2, tutorial_y, 260, 48),
                "Перепройти обучение",
                self._replay_tutorial,
                font_size=20,
            ))

    def _replay_tutorial(self):
        """Запускает туториал заново, не трогая сохранения."""
        from core.run_state import RunState
        from core.scenes.game import GameScene

        # Временное состояние — не привязано к слоту сохранения.
        self.app.run_state = RunState(tutorial_completed=False)
        self.app.scenes.switch_to(GameScene(self.app, level_index=0))

    # --- действия ---

    def _set_mode(self, mode):
        self.app.apply_display(mode=mode)

    def _set_size(self, size):
        self.app.apply_display(size=size)

    def _start_rebind(self, action):
        self._awaiting_action = action

    def _binding_label(self, action, label):
        if self._awaiting_action == action:
            return f"{label}: нажмите клавишу…"
        key_name = pygame.key.name(self.app.bindings.get(action))
        return f"{label}: {key_name.upper()}"

    def _finish_rebind(self, key):
        action = self._awaiting_action
        self._awaiting_action = None
        self.app.set_binding(action, key)

    def _back(self):
        from core.scenes.menu import MenuScene
        self.app.scenes.switch_to(MenuScene(self.app))

    # --- ввод ---

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.app.quit()
            return

        # 1. Режим ребинда: следующий KEYDOWN назначается.
        if self._awaiting_action is not None:
            if event.type == pygame.KEYDOWN:
                self._finish_rebind(event.key)
                return

        # 2. ESC — всегда «назад», даже во время скролла.
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._back()
            return

        # 3. Фикс-кнопка «Назад» вне скролла.
        self._back_button.handle_event(event)

        # 4. Wheel — на scroll, без пересчёта координат.
        if self.scroll.handle_wheel(event):
            return

        # 5. Клики/движения — в кнопки только если попали в viewport.
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                          pygame.MOUSEMOTION):
            pos = event.pos
            if not self.scroll.contains(pos):
                return
            # Пересчитать в виртуальные координаты.
            virtual_pos = self.scroll.translate(pos)
            new_event = pygame.event.Event(
                event.type,
                {**event.dict, "pos": virtual_pos},
            )
            for b in self.buttons:
                b.handle_event(new_event)
            return

        # 6. Прочие события — на всякий случай в кнопки (сейчас не
        # нужны, но не мешает).
        for b in self.buttons:
            b.handle_event(event)

    # --- отрисовка ---

    def draw(self, surface):
        surface.fill(BG)

        w, h = self.app.logical_size

        # Заголовок — фиксирован сверху.
        title_font = assets.font(40)
        title = title_font.render("Настройки", True, UI_ACCENT)
        surface.blit(title, title.get_rect(center=(w // 2, 50)))

        # Обновляем подписи кнопок управления — зависят от rebind.
        for action, (btn, label) in self._binding_buttons.items():
            btn.label = self._binding_label(action, label)

        # Контент: обрезаем по viewport, сдвигаем на -offset_y.
        surface.set_clip(self.scroll.viewport)
        offset = self.scroll.offset_y

        label_font = assets.font(22)
        sections = [
            ("mode", "Режим окна"),
            ("size", "Размер окна"),
            ("fps", "Ограничитель кадров"),
            ("bindings", "Управление"),
        ]
        if "tutorial" in self._section_title_y:
            sections.append(("tutorial", "Обучение"))

        for key, text in sections:
            vy = self._section_title_y[key]
            screen_y = vy - offset + self.scroll.viewport.top
            label = label_font.render(text, True, (200, 200, 200))
            surface.blit(label, label.get_rect(center=(w // 2, screen_y)))

        # FPS-плашка — тоже в виртуальных координатах.
        fps_screen_y = self._fps_value_rect.centery - offset + self.scroll.viewport.top
        fps_rect_screen = pygame.Rect(
            self._fps_value_rect.left, fps_screen_y - self._fps_value_rect.height // 2,
            self._fps_value_rect.width, self._fps_value_rect.height,
        )
        pygame.draw.rect(surface, (45, 40, 60), fps_rect_screen,
                         border_radius=8)
        pygame.draw.rect(surface, (140, 130, 160), fps_rect_screen,
                         width=2, border_radius=8)
        fps_font = assets.font(24)
        fps_text = fps_font.render(str(self.app.fps), True, (240, 220, 120))
        surface.blit(fps_text, fps_text.get_rect(center=fps_rect_screen.center))

        # Кнопки — со смещением. Button.draw использует self.rect,
        # поэтому рисуем вручную со сдвинутым rect.
        for b in self.buttons:
            self._draw_button_offset(surface, b, offset)

        surface.set_clip(None)

        # Скроллбар поверх — но вне клипа, он не должен обрезаться.
        self.scroll.draw_bar(surface)

        # Кнопка «Назад» — фиксирована.
        self._back_button.draw(surface)

    def _draw_button_offset(self, surface, button, offset):
        """Нарисовать кнопку так, будто её rect сдвинут на
        viewport.top - offset по Y. Формула та же, что у заголовков
        и плашки FPS — иначе визуальные слои разъезжаются."""
        original = button.rect
        button.rect = original.move(0, self.scroll.viewport.top - offset)
        try:
            button.draw(surface)
        finally:
            button.rect = original

