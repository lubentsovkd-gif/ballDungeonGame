# Слайм: конкретный враг. Только конфиг, конструктор и фабрика.

import pygame

from entities.enemy import Enemy
from enemies.slime.slime_config import SlimeConfig, SLIME_CONFIG
from systems.behaviors import TrainBehavior

class Slime(Enemy):
    def __init__(self, center, hp=None, config=None):
        config = config or SLIME_CONFIG
        w, h = config.size
        rect = pygame.Rect(center[0] - w // 2, center[1] - h // 2, w, h)
        behavior = TrainBehavior(step=h)
        super().__init__(rect, config=config, behavior=behavior)

        if hp is not None:
            self.hp = hp
            self.max_hp = hp

    def spawn_successor(self, hp):
        return Slime(
            (self.rect.centerx, self.rect.centery),
            hp=hp,
            config=self.config,
        )