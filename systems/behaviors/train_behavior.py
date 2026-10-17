# Поезд слаймов. За ход:
#   1. Если голова в зоне героя — атака, ничего не двигаем.
#   2. Если клетка ниже головы свободна — весь поезд едет вниз.
#      Хвост оставляет придатка в своей старой клетке.
#   3. Если путь вниз закрыт, но занят обычным препятствием (стена,
#      блок, моб другого типа) — поезд пробует сдвинуться влево или
#      вправо, если все его клетки в новом столбце свободны.
#   4. Если путь вниз закрыт «другим паровозиком» того же типа или
#      сдвинуться вбок нельзя — пропускаем ход.

from settings import TRAIN_TOLERANCE, BASE_ATTACK_ROWS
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
        grid = context.room.grid

        # 1. Атака — без эффекта движения.
        if context.hero is not None and self._in_attack_range(head, context):
            head.attack(context.hero)
            self._mark_all(train, context)
            return

        # 2. Вниз — с вертикальным squash.
        if self._can_move_down(head, grid):
            tail_col, tail_row = grid.world_to_cell(*enemy.rect.center)
            self._move_train(train, context, drow=1, dcol=0)
            successor_hp = int(enemy.hp) // 2
            if successor_hp > 0:
                successor = enemy.spawn_successor(successor_hp)
                context.room.spawn_at(successor, tail_col, tail_row)
            self._mark_all(train, context, dy=grid.tile_size)
            return

        # 3. Вниз закрыто «своим» — пропуск хода без движения.
        if self._blocked_by_same_type(head, grid):
            self._mark_all(train, context)
            return

        # 4. Сдвиг вбок — с горизонтальным slide-squash.
        for dcol in (-1, 1):
            if self._can_move_sideways(train, grid, dcol):
                self._move_train(train, context, drow=0, dcol=dcol)
                self._mark_all(train, context, dx=dcol * grid.tile_size)
                return

        # 5. Никуда не можем.
        self._mark_all(train, context)

    # --- проверки ---

    def _can_move_down(self, head, grid):
        col, row = grid.world_to_cell(*head.rect.center)
        return grid.is_free(col, row + 1)

    def _can_move_sideways(self, train, grid, dcol):
        for s in train:
            col, row = grid.world_to_cell(*s.rect.center)
            if not grid.is_free(col + dcol, row):
                return False
        return True

    def _blocked_by_same_type(self, head, grid):
        col, row = grid.world_to_cell(*head.rect.center)
        if not grid.in_bounds(col, row + 1):
            return False
        occupant = grid.occupant_at(col, row + 1)
        if occupant is None:
            return False
        return isinstance(occupant, type(head)) and self.link(head, occupant)

    # --- исполнение ---

    def _move_train(self, train, context, drow, dcol):
        grid = context.room.grid
        cells = [grid.world_to_cell(*s.rect.center) for s in train]
        for col, row in cells:
            grid.release(col, row)
        for s, (col, row) in zip(train, cells):
            new_col = col + dcol
            new_row = row + drow
            cx, cy = grid.cell_center(new_col, new_row)
            s.rect.center = (cx, cy)
            grid.occupy(new_col, new_row, s)

    def _spawn_successor(self, enemy, context, tail_col, tail_row):
        successor_hp = enemy.hp // 2
        if successor_hp <= 0:
            return
        successor = enemy.spawn_successor(successor_hp)
        context.room.spawn_at(successor, tail_col, tail_row)

    def _mark_all(self, train, context, dx=0, dy=0):
        for s in train:
            context.mark_moved(s)
            if dx or dy:
                s.on_moved(dx, dy)

    # --- вспомогательное ---

    def _in_attack_range(self, slime, context):
        grid = context.room.grid
        _, row = grid.world_to_cell(*slime.rect.center)
        return row >= grid.rows - BASE_ATTACK_ROWS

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