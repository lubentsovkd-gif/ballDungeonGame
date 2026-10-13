# Squash — визуальное «расширение вниз» при сдвиге.

import math
import pygame

from systems.effects.effect import Effect


class Squash(Effect):
    """
    Параметры:
        shift       — на сколько пикселей сущность сдвинулась вниз за ход.
                      Положительное число = движение вниз. Обычно step
                      поезда (высота спрайта). От знака shift зависит
                      направление «растяжения»: при отрицательном — вверх.
        duration    — длительность анимации, в секундах.
        stretch     — пиковое удлинение как доля от rect.height.
                      0.4 = слайм растянется на 40% от своей высоты.
                      0 = просто сдвинется без растяжения.
        width_ratio — какая доля удлинения уходит в ширину.
                      0.5 = на каждый пиксель в высоту добавляется
                      0.5 пикселя в ширину (сохраняет «объём»).
                      0 = ширина не меняется.
    """

    def __init__(self, shift, duration=0.2, stretch=0.5, width_ratio=0):
        self.shift = shift
        self.duration = duration
        self.stretch = stretch
        self.width_ratio = width_ratio
        self.remaining = duration
        self.alive = True

    def update(self, dt):
        self.remaining -= dt
        if self.remaining <= 0:
            self.alive = False

    def modify_rect(self, rect):
        t = 1.0 - max(0.0, self.remaining / self.duration)

        top_offset = self.shift * (1.0 - t) ** 2
        top = rect.top - int(top_offset)

        bottom_base = rect.bottom - int(self.shift * (1.0 - t))
        stretch_extra = self.stretch * rect.height * math.sin(t * math.pi)
        bottom = bottom_base + int(stretch_extra)

        height = max(1, bottom - top)

        extra_h = height - rect.height
        extra_w = int(extra_h * self.width_ratio)
        new_w = rect.width + extra_w

        return pygame.Rect(
            rect.centerx - new_w // 2,
            top,
            new_w,
            height,
        )