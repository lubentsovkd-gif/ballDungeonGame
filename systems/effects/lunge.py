# Визуальный выпад к цели и обратно. Физический rect не меняется:
# offset добавляется при отрисовке, максимум — на середине анимации,
# ноль на концах. Направление и дистанция определяются из текущего
# rect и переданного target.

import math
import pygame

from systems.effects.effect import Effect


class Lunge(Effect):
    """
    target         — точка, к которой идёт выпад (Vector2-совместимо).
                     Снимок берётся в момент вызова, дальнейшие
                     движения цели не влияют на траекторию.
    duration       — длительность, сек.
    distance_ratio — какую долю пути до target проходит выпад
                     на пике. 0.8 = почти достигает.
    max_ratio      — предел выпада относительно ширины спрайта,
                     чтобы далёкая цель не улетела слишком.
    """

    def __init__(self, target, duration=0.4, distance_ratio=0.8, max_ratio=1.5):
        self.target = pygame.Vector2(target)
        self.duration = duration
        self.remaining = duration
        self.distance_ratio = distance_ratio
        self.max_ratio = max_ratio
        self.alive = True
        self._direction = pygame.Vector2(0, 0)
        self._max_offset = 0.0
        self._initialized = False

    def update(self, dt):
        self.remaining -= dt
        if self.remaining <= 0:
            self.alive = False

    def modify_rect(self, rect):
        # На первом вызове захватываем исходную позицию — она нужна
        # только для вычисления направления, дальше не используется.
        if not self._initialized:
            self._initialized = True
            origin = pygame.Vector2(rect.centerx, rect.centery)
            delta = self.target - origin
            dist = delta.length()
            if dist > 0.001:
                self._direction = delta / dist
                self._max_offset = min(
                    dist * self.distance_ratio,
                    rect.width * self.max_ratio,
                )

        t = 1.0 - max(0.0, self.remaining / self.duration)
        # sin(pi*t): 0 в начале, 1 в середине, 0 в конце.
        progress = math.sin(t * math.pi)
        offset = self._direction * (self._max_offset * progress)
        return rect.move(int(offset.x), int(offset.y))