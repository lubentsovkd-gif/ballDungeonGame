from systems.behaviors.behavior import Behavior


DEFAULT_TOLERANCE = 4


class TrainBehavior(Behavior):
    def __init__(self, step, tolerance=DEFAULT_TOLERANCE, link=None):
        self.step = step
        self.tolerance = tolerance
        self.link = link or (lambda a, b: type(a) is type(b))

    def on_turn(self, enemy, context):
        # Если меня уже сдвинули в этом ходу как часть чужого поезда — выход.
        # Это и есть защита от «рвущихся» слаймов, когда несколько поездов
        # претендуют на одно и то же звено снизу.
        if context.is_moved(enemy):
            return

        if self._find_above(enemy, context) is not None:
            return  # не хвост — двигает хвост

        train = self._collect(enemy, context)
        head = train[-1]

        if head.rect.bottom + self.step > context.room.floor_y:
            return

        successor_hp = enemy.hp // 2
        if successor_hp > 0:
            context.room.spawn(enemy.spawn_successor(successor_hp))

        for s in train:
            s.rect.y += self.step
            context.mark_moved(s)
            s.on_moved(self.step)

    def _find_above(self, node, context):
        for b in context.room.blocks:
            if b is node or not isinstance(b, type(node)):
                continue
            if context.is_moved(b):
                continue
            if self.link(node, b) and self._is_connected(node, b, b_above_a=True):
                return b
        return None

    def _find_below(self, node, context):
        for b in context.room.blocks:
            if b is node or not isinstance(b, type(node)):
                continue
            if context.is_moved(b):
                continue
            if self.link(node, b) and self._is_connected(node, b, b_above_a=False):
                return b
        return None

    def _is_connected(self, a, b, b_above_a):
        same_column = abs(a.rect.centerx - b.rect.centerx) <= self.tolerance
        if not same_column:
            return False
        if b_above_a:
            return abs(b.rect.bottom - a.rect.top) <= self.tolerance
        return abs(b.rect.top - a.rect.bottom) <= self.tolerance

    def _collect(self, top, context):
        train = [top]
        current = top
        while True:
            below = self._find_below(current, context)
            if below is None:
                return train
            train.append(below)
            current = below