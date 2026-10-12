# Круглый блок: коллизия «круг vs круг».

import pygame

from systems import assets
from entities.block.block import Block
from settings import BLOCK_COLOR


class CircleBlock(Block):
    def __init__(self, center, radius, color=BLOCK_COLOR, texture=None, hp=None):
        center = pygame.Vector2(center)
        rect = pygame.Rect(
            center.x - radius, center.y - radius, radius * 2, radius * 2
        )
        super().__init__(rect, color, texture, hp)
        self.center = center
        self.radius = radius

    def collide_circle(self, circle):
        delta = circle.pos - self.center
        d = delta.length()
        r_sum = self.radius + circle.radius
        if d >= r_sum:
            return None
        if d == 0:
            return pygame.Vector2(0, -1), r_sum
        return delta / d, r_sum - d

    def draw(self, surface):
        img = assets.image(self.texture, (self.radius * 2, self.radius * 2)) if self.texture else None
        if img is not None:
            rect = img.get_rect(center=self.center)
            surface.blit(img, rect)
        else:
            pygame.draw.circle(surface, self.color, self.center, self.radius)