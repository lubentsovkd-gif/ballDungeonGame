# Room — контейнер. Не знает ни про героя, ни про врагов.
# Только хранит блоки, шлёт им сигналы, рисует фон и блоки.

import pygame

from systems import assets
from entities.block import RectBlock
from settings import WALL_COLOR, BG

WALL_THICKNESS = 16

class Room:
    def __init__(self, screen_rect):
        self.screen_rect = screen_rect
        self.blocks = []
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

    def enemy_turn(self):
        snapshot = list(self.blocks)
        for b in snapshot:
            b.on_turn(self)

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