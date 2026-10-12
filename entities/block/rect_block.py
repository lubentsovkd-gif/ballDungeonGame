# Прямоугольный блок: коллизия «круг vs AABB».

import pygame

from systems import assets
from entities.block.block import Block


class RectBlock(Block):
    def collide_circle(self, circle):
        cx = max(self.rect.left, min(circle.pos.x, self.rect.right))
        cy = max(self.rect.top,  min(circle.pos.y, self.rect.bottom))
        dx = circle.pos.x - cx
        dy = circle.pos.y - cy
        d2 = dx * dx + dy * dy

        if d2 >= circle.radius * circle.radius:
            return None

        if d2 == 0:
            left   = circle.pos.x - self.rect.left
            right  = self.rect.right - circle.pos.x
            top    = circle.pos.y - self.rect.top
            bottom = self.rect.bottom - circle.pos.y
            m = min(left, right, top, bottom)
            if m == left:
                return pygame.Vector2(-1, 0), circle.radius + left
            if m == right:
                return pygame.Vector2(1, 0), circle.radius + right
            if m == top:
                return pygame.Vector2(0, -1), circle.radius + top
            return pygame.Vector2(0, 1), circle.radius + bottom

        d = d2 ** 0.5
        return pygame.Vector2(dx / d, dy / d), circle.radius - d

    def draw(self, surface):
        img = assets.image(self.texture, self.rect.size) if self.texture else None
        if img is not None:
            surface.blit(img, self.rect.topleft)
        else:
            pygame.draw.rect(surface, self.color, self.rect)