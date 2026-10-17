import pygame

from core.scenes.widgets.text import wrap_text
from systems import assets


ICON_SIZE = 56
ICON_GAP = 8
PADDING = 16
TOOLTIP_W = 220
TOOLTIP_PAD = 12
TOOLTIP_ICON = 48
WHEEL_STEP = 48


class ItemListWidget:
    def __init__(self, rect, run_state):
        self.rect = pygame.Rect(rect)
        self.run_state = run_state
        self._hovered_index = None
        self._scroll_y = 0

    @property
    def _content_height(self):
        n = len(self.run_state.items)
        if n == 0:
            return 0
        return PADDING + n * ICON_SIZE + (n - 1) * ICON_GAP + PADDING

    @property
    def _max_scroll(self):
        return max(0, self._content_height - self.rect.height)

    def _clamp_scroll(self):
        self._scroll_y = max(0, min(self._scroll_y, self._max_scroll))

    def _icon_virtual_rect(self, index):
        """Виртуальный rect иконки внутри контента — до скролла."""
        x_right = self.rect.width - PADDING
        y = PADDING + index * (ICON_SIZE + ICON_GAP)
        return pygame.Rect(
            x_right - ICON_SIZE, y, ICON_SIZE, ICON_SIZE,
        )

    def _icon_screen_rect(self, index):
        vr = self._icon_virtual_rect(index)
        return vr.move(self.rect.left, self.rect.top - self._scroll_y)

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            # Скролл только если мышь над панелью.
            mx, my = pygame.mouse.get_pos()
            if self.rect.collidepoint((mx, my)) and self._max_scroll > 0:
                self._scroll_y -= event.y * WHEEL_STEP
                self._clamp_scroll()
                return True
            return False

        if event.type == pygame.MOUSEMOTION:
            self._hovered_index = None
            for i in range(len(self.run_state.items)):
                r = self._icon_screen_rect(i)
                if not self.rect.colliderect(r):
                    continue
                if r.collidepoint(event.pos):
                    self._hovered_index = i
                    break
            return False

        return False

    def update(self, dt):
        pass

    def draw(self, surface):
        # Обрезаем рисование по панели — иначе иконки вылезут
        # за её пределы при скролле.
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        for i, item in enumerate(self.run_state.items):
            rect = self._icon_screen_rect(i)
            img = assets.image(item.texture, (ICON_SIZE, ICON_SIZE))
            if img is not None:
                surface.blit(img, rect.topleft)
            else:
                pygame.draw.rect(surface, (100, 100, 100), rect)

        surface.set_clip(prev_clip)

        # Скроллбар — вне клипа (хотя он справа, всё равно).
        self._draw_scrollbar(surface)

        # Тултип рисуется поверх всего, вне clip, чтобы не обрезался
        # при наведении на нижнюю иконку.
        if (self._hovered_index is not None
                and 0 <= self._hovered_index < len(self.run_state.items)):
            item = self.run_state.items[self._hovered_index]
            anchor = self._icon_screen_rect(self._hovered_index)
            self._draw_tooltip(surface, item, anchor)

    def _draw_scrollbar(self, surface):
        if self._max_scroll <= 0:
            return
        bar_w = 6
        bar_x = self.rect.right - bar_w - 4
        track = pygame.Rect(
            bar_x, self.rect.top + 8, bar_w, self.rect.height - 16,
        )
        pygame.draw.rect(surface, (40, 35, 52), track, border_radius=3)
        thumb_h = max(
            24,
            int(track.height * self.rect.height / self._content_height),
        )
        thumb_y = track.top + int(
            (track.height - thumb_h) * self._scroll_y / self._max_scroll
        )
        thumb = pygame.Rect(bar_x, thumb_y, bar_w, thumb_h)
        pygame.draw.rect(surface, (140, 130, 160), thumb, border_radius=3)

    def _draw_tooltip(self, surface, item, anchor):
        name_font = assets.font(20)
        desc_font = assets.font(14)

        name_surf = name_font.render(item.name, True, (240, 220, 120))
        desc_lines = wrap_text(
            item.description, desc_font, TOOLTIP_W - 2 * TOOLTIP_PAD,
        )

        line_h = 18
        h = (
            TOOLTIP_PAD
            + name_surf.get_height() + 6
            + TOOLTIP_ICON + 6
            + len(desc_lines) * line_h
            + TOOLTIP_PAD
        )

        tooltip_rect = pygame.Rect(
            anchor.left - 8 - TOOLTIP_W, anchor.top,
            TOOLTIP_W, h,
        )
        if tooltip_rect.left < 0:
            tooltip_rect.left = 0

        pygame.draw.rect(surface, (40, 35, 52), tooltip_rect, border_radius=8)
        pygame.draw.rect(
            surface, (140, 130, 160), tooltip_rect, 2, border_radius=8,
        )

        cx = tooltip_rect.centerx
        y = tooltip_rect.top + TOOLTIP_PAD

        surface.blit(name_surf, name_surf.get_rect(
            center=(cx, y + name_surf.get_height() // 2)))
        y += name_surf.get_height() + 6

        icon = assets.image(item.texture, (TOOLTIP_ICON, TOOLTIP_ICON))
        if icon is not None:
            surface.blit(icon, icon.get_rect(
                center=(cx, y + TOOLTIP_ICON // 2)))
        y += TOOLTIP_ICON + 6

        for line in desc_lines:
            line_surf = desc_font.render(line, True, (200, 200, 200))
            surface.blit(line_surf, line_surf.get_rect(
                center=(cx, y + line_h // 2)))
            y += line_h