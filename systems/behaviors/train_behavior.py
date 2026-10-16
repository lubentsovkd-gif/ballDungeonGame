from settings import TRAIN_TOLERANCE, BASE_ATTACK_RANGE
from systems.behaviors.behavior import Behavior


class TrainBehavior(Behavior):
    def __init__(self, tolerance=TRAIN_TOLERANCE, link=None):
        self.tolerance = tolerance
        self.link = link or (lambda a, b: type(a) is type(b))

    def on_turn(self, enemy, context):
        if context.is_moved(enemy):
            return
        if self._find_above(enemy, context) is not None:
            return

        train = self._collect(enemy, context)
        head = train[-1]

        if context.hero is not None and self._in_attack_range(head, context.hero):
            head.attack(context.hero)
            for s in train:
                context.mark_moved(s)
            return

        grid = context.room.grid
        step = grid.tile_size

        head_col, head_row = grid.world_to_cell(*head.rect.center)
        if head_row + 1 >= grid.rows:
            return

        tail_col, tail_row = grid.world_to_cell(*enemy.rect.center)

        for s in train:
            col, row = grid.world_to_cell(*s.rect.center)
            grid.release(col, row)

        for s in reversed(train):
            col, row = grid.world_to_cell(*s.rect.center)
            new_row = row + 1
            cx, cy = grid.cell_center(col, new_row)
            s.rect.center = (cx, cy)
            grid.occupy(col, new_row, s)

        successor_hp = enemy.hp // 2
        if successor_hp > 0:
            successor = enemy.spawn_successor(successor_hp)
            context.room.spawn_at(successor, tail_col, tail_row)

        for s in train:
            context.mark_moved(s)
            s.on_moved(step)

    def _in_attack_range(self, slime, hero):
        hero_top = hero._base_rect().top
        gap = hero_top - slime.rect.bottom
        return gap <= BASE_ATTACK_RANGE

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