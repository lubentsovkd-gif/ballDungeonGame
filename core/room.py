# Room — контейнер всего, что есть в комнате: стены, препятствия, враги.
# Не знает ни про героя, ни про снаряды. Просто хранит блоки и умеет
# их рисовать.

import pygame

import assets
from entities.block import RectBlock
from settings import (
    WALL_THICKNESS, WALL_COLOR, BLOCK_COLOR, BG, SLIME_IMG_SIZE,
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
        # Пара слаймов — пока просто прямоугольные препятствия с текстурой.
        # Когда дойдёт до урона, они станут отдельным классом Slime,
        # но интерфейс collide_circle останется тот же.
        cx, cy = self.screen_rect.centerx, self.screen_rect.centery
        w, h = SLIME_IMG_SIZE

        def slime(center_xy):
            # Локальная функция-хелпер: делает RectBlock с центром в center_xy.
            # Внутри RectBlock нам нужен левый-верхний угол, поэтому
            # вычитаем половину размера.
            return RectBlock(
                pygame.Rect(center_xy[0] - w // 2, center_xy[1] - h // 2, w, h),
                color=BLOCK_COLOR,
                texture="slime.png",
            )

        self.blocks += [
            slime((cx - 160, cy - 20)),
            slime((cx,       cy - 100)),
            slime((cx + 160, cy - 20)),
            slime((cx - 40,  cy + 80)),
        ]

    @property
    def floor_y(self):
        # @property — доступ как к атрибуту: room.floor_y, без скобок.
        # Возвращает y-координату верхней грани нижней стены.
        return self.screen_rect.bottom - WALL_THICKNESS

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