# Поведение «призыв». Теперь использует Grid комнаты, а не перебор
# точек. Гарантированно находит N свободных клеток в зоне призыва.

import random

from systems.behaviors.behavior import Behavior


class SummonBehavior(Behavior):
    def __init__(self, spawn_factory, count=3):
        """
        spawn_factory — callable((cx, cy)) -> Block. Создать врага
                        в центре указанной точки.
        count         — сколько врагов за ход.
        """
        self.spawn_factory = spawn_factory
        self.count = count

    def on_turn(self, enemy, context):
        if context.is_moved(enemy):
            return

        room = context.room
        grid = room.grid

        # Зона призыва — от верхней границы до строки, где стоит
        # призыватель. Слаймы не появятся ниже его уровня.
        _, summoner_row = grid.world_to_cell(*enemy.rect.center)
        col_range = (0, grid.cols - 1)
        row_range = (0, summoner_row)

        cells = grid.free_cells(col_range, row_range)
        random.shuffle(cells)

        for cell in cells[:self.count]:
            cx, cy = grid.cell_center(cell.col, cell.row)
            block = self.spawn_factory((cx, cy))
            # Регистрируем в комнате: занимаем клетку, добавляем
            # в blocks и в групповой порядок.
            room.spawn_at(block, cell.col, cell.row)

        context.mark_moved(enemy)