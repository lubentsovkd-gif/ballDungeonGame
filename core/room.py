import pygame

from systems import assets
from core.turn_context import TurnContext
from entities.block import RectBlock
from settings import WALL_COLOR, BG


WALL_THICKNESS = 16


class Room:
    def __init__(self, screen_rect):
        self.screen_rect = screen_rect
        self.blocks = []
        # Порядок появления групп (по turn_group_key) — приоритет хода.
        # Первые появившиеся ходят первыми.
        self._group_order = {}
        self._next_group_order = 0
        self._build_walls()

    def _build_walls(self):
        r = self.screen_rect
        t = WALL_THICKNESS
        self.blocks += [
            RectBlock(pygame.Rect(r.left,   r.top,        r.width, t), WALL_COLOR),
            RectBlock(pygame.Rect(r.left,   r.bottom - t, r.width, t), WALL_COLOR),
            RectBlock(pygame.Rect(r.left,   r.top,        t, r.height), WALL_COLOR),
            RectBlock(pygame.Rect(r.right - t, r.top,     t, r.height), WALL_COLOR),
        ]

    @property
    def floor_y(self):
        return self.screen_rect.bottom - WALL_THICKNESS

    def spawn(self, block):
        self.blocks.append(block)
        key = block.turn_group_key()
        if key is not None and key not in self._group_order:
            self._group_order[key] = self._next_group_order
            self._next_group_order += 1

    def enemy_turn(self):
        """Ход врагов. Разбивает врагов на группы по turn_group_key,
        сортирует по порядку появления и обрабатывает группы одну
        за другой. Внутри группы враги ходят одновременно — это
        ускоряет ход, если в комнате десятки однотипных врагов."""
        groups = self._group_by_key()
        for key in sorted(groups, key=lambda k: self._group_order.get(k, 0)):
            members = groups[key]
            ctx = TurnContext(self, members)
            for b in members:
                b.on_turn(ctx)

    def _group_by_key(self):
        groups = {}
        for b in self.blocks:
            key = b.turn_group_key()
            if key is None:
                continue
            groups.setdefault(key, []).append(b)
        return groups

    def update(self, dt):
        for b in self.blocks:
            b.update(dt)
        self.blocks = [b for b in self.blocks if b.is_alive()]

    def draw(self, surface):
        bg = assets.image("room.png", self.screen_rect.size)
        if bg is not None:
            surface.blit(bg, self.screen_rect.topleft)
        else:
            pygame.draw.rect(surface, BG, self.screen_rect)

        for b in self.blocks:
            b.draw(surface)