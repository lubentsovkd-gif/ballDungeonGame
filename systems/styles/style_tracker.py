# Учёт стиля за один бросок. Урон копится, убийства множат, ранк
# пересчитывается при каждом событии. Отвечает только за данные —
# отображение делегируется StyleDisplay.

from systems.styles.rank import Rank


class StyleTracker:
    DAMAGE_PER_POINT = 0.1

    def __init__(self, display):
        self.display = display
        self._damage = 0
        self._kills = 0
        self._rank = Rank.NONE

    def begin_throw(self):
        # Счётчики и ранг сбрасываются, но display не трогаем —
        # предыдущий ранг может ещё затухать.
        self._damage = 0
        self._kills = 0
        self._rank = Rank.NONE

    def end_throw(self):
        # Бросок кончился — верхний ранг (если был) уходит в затухание.
        if self._rank is not Rank.NONE:
            self.display.set_rank(None)
        self._damage = 0
        self._kills = 0
        self._rank = Rank.NONE

    def add_damage(self, amount):
        self._damage += amount
        self._refresh()

    def add_kill(self):
        self._kills += 1
        self._refresh()

    def update(self, dt):
        self.display.update(dt)

    def draw(self, surface, anchor):
        self.display.draw(surface, anchor)

    def _refresh(self):
        new_rank = Rank.for_score(self._score())
        if new_rank is not self._rank:
            self._rank = new_rank
            self.display.set_rank(new_rank if new_rank is not Rank.NONE else None)

    def _score(self):
        # Урон * количество убийств * 0.1. Без убийств очков нет.
        if self._kills == 0:
            return 0.0
        return self.DAMAGE_PER_POINT * self._damage * self._kills