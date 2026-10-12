# Стек отображения ранга. Инварианты:
#  - «верхний» ранг рисуется с тряской, поверх всех остальных;
#  - при смене ранга предыдущий верхний уходит в список затухающих;
#  - затухающие рисуются под верхним, альфа линейно идёт к 0.
# Ранг без верхнего и без затухающих не рисуется вообще.

import math


class StyleDisplay:
    def __init__(self, renderer,
                 fade_duration=1.5,
                 shake_duration=0.4,
                 shake_amplitude=20,
                 shake_cycles=3):
        self.renderer = renderer
        self.fade_duration = fade_duration
        self.fade_speed = 255.0 / fade_duration
        self.shake_duration = shake_duration
        self.shake_amplitude = shake_amplitude
        self.shake_cycles = shake_cycles

        self._top = None       # (rank, remaining_shake_t) или None
        self._fading = []      # [(rank, alpha), ...]

    def set_rank(self, rank):
        """rank=None — «ничего поверх», текущий верхний уходит в затухание."""
        if self._top is not None:
            self._fading.append((self._top[0], 255.0))
        if rank is None:
            self._top = None
        else:
            self._top = (rank, self.shake_duration)

    def update(self, dt):
        if self._top is not None:
            rank, t = self._top
            self._top = (rank, max(0.0, t - dt))

        if self._fading:
            still_fading = []
            for rank, alpha in self._fading:
                alpha -= self.fade_speed * dt
                if alpha > 0:
                    still_fading.append((rank, alpha))
            self._fading = still_fading

    def draw(self, surface, anchor):
        for rank, alpha in self._fading:
            self.renderer.draw(surface, rank, anchor, alpha=int(alpha))

        if self._top is not None:
            rank, t = self._top
            dx = self._shake_dx(t)
            self.renderer.draw(surface, rank, anchor, alpha=255, offset=(dx, 0))

    def _shake_dx(self, remaining):
        # Косинус от 1 → -1 → 1, затухающий по амплитуде. При remaining=0
        # даёт ровно ноль, поэтому картинка «садится» в цель без рывка.
        if remaining <= 0:
            return 0
        progress = remaining / self.shake_duration   # 1 → 0
        phase = progress * math.tau * self.shake_cycles
        return self.shake_amplitude * progress * math.cos(phase)