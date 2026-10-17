# Вертикальный скролл. Хранит виртуальную высоту контента и текущее
# смещение. Рисовать контент — обязанность вызывающего: он сам делает
# set_clip и сдвигает всё на -offset_y. Виджет отвечает только за
# состояние скролла, wheel и полосу прокрутки.

import pygame


class Scroll:
    def __init__(self, viewport, content_height, bar_width=8,
                 wheel_step=48):
        self.viewport = pygame.Rect(viewport)
        self.content_height = content_height
        self.bar_width = bar_width
        self.wheel_step = wheel_step
        self.offset_y = 0

    @property
    def max_offset(self):
        return max(0, self.content_height - self.viewport.height)

    def handle_wheel(self, event):
        """Обработать MOUSEWHEEL. Возвращает True, если что-то
        изменилось — вызывающий может это использовать, чтобы
        не передавать событие дальше."""
        if event.type != pygame.MOUSEWHEEL:
            return False
        if self.max_offset <= 0:
            return False
        # event.y: +1 — вверх (к началу), -1 — вниз (к концу).
        self.offset_y -= event.y * self.wheel_step
        self._clamp()
        return True

    def translate(self, pos):
        """Экранная точка → виртуальная (в координатах контента)."""
        x, y = pos
        return (x, y - self.viewport.top + self.offset_y)

    def to_screen(self, y):
        """Виртуальный y → экранный y."""
        return y - self.offset_y + self.viewport.top

    def contains(self, pos):
        return self.viewport.collidepoint(pos)

    def _clamp(self):
        self.offset_y = max(0, min(self.offset_y, self.max_offset))

    def draw_bar(self, surface):
        if self.max_offset <= 0:
            return
        bar_x = self.viewport.right - self.bar_width - 4
        track = pygame.Rect(
            bar_x, self.viewport.top, self.bar_width, self.viewport.height,
        )
        pygame.draw.rect(surface, (40, 35, 52), track, border_radius=4)

        thumb_h = max(
            30,
            int(self.viewport.height * self.viewport.height
                / self.content_height),
        )
        thumb_y = self.viewport.top + int(
            (self.viewport.height - thumb_h) * self.offset_y / self.max_offset
        )
        thumb = pygame.Rect(bar_x, thumb_y, self.bar_width, thumb_h)
        pygame.draw.rect(surface, (140, 130, 160), thumb, border_radius=4)