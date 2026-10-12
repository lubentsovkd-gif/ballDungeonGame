# Быстрая проверка «может ли вообще быть столкновение» по AABB.
# Публичная функция — другие системы тоже могут её использовать.

import pygame


def broadphase(circle, block):
    r = circle.radius
    aabb = pygame.Rect(circle.pos.x - r, circle.pos.y - r, r * 2, r * 2)
    return block.rect.colliderect(aabb)