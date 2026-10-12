# Поезд: цепочка врагов одного типа, примыкающих друг к другу по вертикали.
# Хвост (верхний) оставляет за собой придатка с hp // 2, вся цепочка
# сдвигается вниз на step. Работает с любым Enemy, умеющим spawn_successor.

from settings import TRAIN_TOLERANCE
from systems.behaviors.behavior import Behavior


class TrainBehavior(Behavior):
    def __init__(self, step, tolerance=TRAIN_TOLERANCE, link=None):
        self.step = step
        self.tolerance = tolerance
        # link(a, b) → bool: можно ли считать a и b соседями одного поезда.
        # По умолчанию — враги одного типа.
        self.link = link or (lambda a, b: type(a) is type(b))

    def on_turn(self, enemy, room):
        if self._find_above(enemy, room) is not None:
            return  # не хвост — меня сдвинет хвост

        train = self._collect(enemy, room)
        head = train[-1]

        if head.rect.bottom + self.step > room.floor_y:
            return

        successor_hp = enemy.hp // 2
        if successor_hp > 0:
            room.spawn(enemy.spawn_successor(successor_hp))

        for s in train:
            s.rect.y += self.step

    def _find_above(self, node, room):
        for b in room.blocks:
            if b is node or not isinstance(b, type(node)):
                continue
            if self.link(node, b) and self._is_connected(node, b, b_above_a=True):
                return b
        return None

    def _find_below(self, node, room):
        for b in room.blocks:
            if b is node or not isinstance(b, type(node)):
                continue
            if self.link(node, b) and self._is_connected(node, b, b_above_a=False):
                return b
        return None

    def _is_connected(self, a, b, b_above_a):
        """True, если b примыкает к a сверху (b_above_a=True) или снизу (False)."""
        same_column = abs(a.rect.centerx - b.rect.centerx) <= self.tolerance
        if not same_column:
            return False
        if b_above_a:
            # b сверху: низ b касается верха a
            return abs(b.rect.bottom - a.rect.top) <= self.tolerance
        # b снизу: верх b касается низа a
        return abs(b.rect.top - a.rect.bottom) <= self.tolerance

    def _collect(self, top, room):
        train = [top]
        current = top
        while True:
            below = self._find_below(current, room)
            if below is None:
                return train
            train.append(below)
            current = below