# База для всего, что стоит в комнате и участвует в коллизиях.
# Только контракт: rect, hp, is_alive, on_hit, on_turn, update, draw.
# Никакой конкретной геометрии и никакой отрисовки.

import pygame

from settings import BLOCK_COLOR


class Block:
    def __init__(self, rect, color=BLOCK_COLOR, texture=None, hp=None):
        self.rect = pygame.Rect(rect)
        self.color = color
        self.texture = texture
        self.solid = True

        # hp=None — неуязвимый блок (стена, ящик). Иначе — сколько
        # попаданий выдержит. max_hp нужен для полоски/эффектов.
        self.hp = hp
        self.max_hp = hp

    def collide_circle(self, circle):
        """(normal, penetration) или None. Переопределяют наследники."""
        return None

    def is_alive(self):
        return self.hp is None or self.hp > 0

    def on_hit(self, damage, impact_dir=None):
        """Применяет урон. Возвращает применённый урон (0 если неуязвим)."""
        if self.hp is None:
            return 0
        self.hp -= damage
        return damage

    def on_turn(self, room):
        """Ход врагов. По умолчанию — ничего."""
        pass

    def update(self, dt):
        """Статичные блоки ничего не делают. Подвижные переопределяют."""
        pass

    def draw(self, surface):
        raise NotImplementedError