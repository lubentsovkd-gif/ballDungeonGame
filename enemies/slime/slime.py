import pygame

from entities.enemy import Enemy
from enemies.slime.slime_config import default_slime
from settings import ROOM_TILE_SIZE
from systems.behaviors import TrainBehavior
from systems.effects import Lunge


class Slime(Enemy):
    def __init__(self, center, hp=None, config=None,
                 cell_size=ROOM_TILE_SIZE):
        config = config or default_slime
        rect = pygame.Rect(
            center[0] - cell_size // 2, center[1] - cell_size // 2,
            cell_size, cell_size,
        )
        behavior = TrainBehavior()
        super().__init__(rect, config=config, behavior=behavior)

        if hp is not None:
            self.hp = hp
            self.max_hp = hp

    def spawn_successor(self, hp):
        return Slime(
            (self.rect.centerx, self.rect.centery),
            hp=hp,
            config=self.config,
            cell_size=self.rect.width,
        )

    def attack(self, target_hero):
        self.effects.append(Lunge(target=target_hero.pos))
        target_hero.take_damage(self.config.attack_damage)