import pygame

from settings import BLOCK_COLOR


class Block:
    def __init__(self, rect, color=BLOCK_COLOR, texture=None, hp=None):
        self.rect = pygame.Rect(rect)
        self.color = color
        self.texture = texture
        self.solid = True
        self.hp = hp
        self.max_hp = hp

    def collide_circle(self, circle):
        return None

    def is_alive(self):
        return self.hp is None or self.hp > 0

    def on_hit(self, damage, impact_dir=None):
        if self.hp is None:
            return 0
        self.hp -= damage
        return damage

    def turn_group_key(self):
        """Ключ группировки хода. None — блок не участвует в ходах
        (стены, статичные препятствия)."""
        return None

    def on_turn(self, context):
        """Ход врагов. По умолчанию ничего не делает."""
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        raise NotImplementedError

    def draw_overlay(self, surface):
        pass