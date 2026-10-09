# Room — контейнер всего, что есть в комнате: стены, препятствия, враги.
# Не знает ни про героя, ни про снаряды. Просто хранит блоки и умеет
# их рисовать.

import pygame

import assets
from entities.block import RectBlock
from entities.enemies.slime import Slime
from settings import (
    WALL_THICKNESS, WALL_COLOR, BLOCK_COLOR, BG, SLIME_IMG_SIZE, SLIME_STEP, TRAIN_TOLERANCE,
)


class Room:
    def __init__(self, screen_rect):
        self.screen_rect = screen_rect   # Rect всей комнаты (обычно — весь экран)
        self.blocks = []                 # все блоки: стены + препятствия + враги
        self._build_walls()
        self._build_slimes()

    def _build_walls(self):
        # Стены — это четыре RectBlock'а по краям. Толщина — WALL_THICKNESS.
        # Верхняя стена: во всю ширину, сверху. И так далее.
        r = self.screen_rect
        t = WALL_THICKNESS
        self.blocks += [
            RectBlock(pygame.Rect(r.left,   r.top,          r.width, t), WALL_COLOR),
            RectBlock(pygame.Rect(r.left,   r.bottom - t,   r.width, t), WALL_COLOR),
            RectBlock(pygame.Rect(r.left,   r.top,          t, r.height), WALL_COLOR),
            RectBlock(pygame.Rect(r.right - t, r.top,       t, r.height), WALL_COLOR),
        ]

    def _build_slimes(self):
        cx, cy = self.screen_rect.centerx, self.screen_rect.centery
        self.blocks += [
            Slime((cx - 160, cy - 20)),
            Slime((cx,       cy - 100)),
            Slime((cx + 160, cy - 20)),
            Slime((cx - 40,  cy + 80)),
        ]

    @property
    def floor_y(self):
        # @property — доступ как к атрибуту: room.floor_y, без скобок.
        # Возвращает y-координату верхней грани нижней стены.
        return self.screen_rect.bottom - WALL_THICKNESS

    def spawn(self, block):
        """Добавить новый блок в комнату во время игры.
        Отдельный метод, а не room.blocks.append(), — чтобы потом можно было
        навесить спавн-эффекты, звуки, анимации в одном месте."""
        self.blocks.append(block)

    def enemy_turn(self):
        """Ход врагов. Room не знает, кто как ходит — просто шлёт сигнал.
        Снимок списка: on_turn может добавлять новые блоки через spawn,
        и мы не хотим, чтобы они получили ход в этом же тике."""
        snapshot = list(self.blocks)
        for b in snapshot:
            b.on_turn(self)

    def update(self, dt):
        # 1) Тикаем все блоки. Большинство update() ничего не делает,
        #    но слаймы в нём уменьшают счётчик вспышки.
        for b in self.blocks:
            b.update(dt)

        # 2) Убираем мёртвых. Списочное включение дешевле ручного del.
        #    Порядок блоков сохраняется — важно для порядка отрисовки.
        self.blocks = [b for b in self.blocks if b.is_alive()]

    def draw(self, surface):
        # Фон: пробуем загрузить текстуру. Если её нет — assets.image
        # вернёт None, и мы зальём прямоугольник цветом.
        bg = assets.image("room.png", self.screen_rect.size)
        if bg is not None:
            surface.blit(bg, self.screen_rect.topleft)
        else:
            pygame.draw.rect(surface, BG, self.screen_rect)

        # Рисуем блоки поверх фона. Порядок — как в списке.
        # Если враг должен быть визуально под стеной — просто добавить
        # его в список раньше.
        for b in self.blocks:
            b.draw(surface)