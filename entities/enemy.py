# База для всех врагов: hp (от Block), список эффектов, поведение и рендерер.
# Никакой конкретики: ни слайма, ни тряски, ни hp-текста.

import pygame

from entities.block import RectBlock
from systems.effects import HitFlash, Shake
from systems.renderers import EnemyRenderer


class Enemy(RectBlock):
    def __init__(self, rect, config, behavior=None, renderer=None):
        super().__init__(
            rect,
            color=config.color,
            texture=config.texture,
            hp=config.hp,
        )
        self.config = config
        self.behavior = behavior
        self.renderer = renderer or EnemyRenderer()
        self.effects = []

    def on_hit(self, damage, impact_dir=None):
        applied = super().on_hit(damage, impact_dir)
        if applied > 0:
            self._react_to_hit(impact_dir)
        return applied

    def _react_to_hit(self, impact_dir):
        """Реакция на попадание. База — вспышка + тряска."""
        self.effects.append(HitFlash())
        self.effects.append(
            Shake(impact_dir if impact_dir is not None else (0, -1))
        )

    def on_turn(self, room):
        if self.behavior is not None:
            self.behavior.on_turn(self, room)

    def spawn_successor(self, hp):
        """Создать такого же врага с указанным hp. База бросает;
        переопределяют те, кому нужно размножение."""
        raise NotImplementedError(
            f"{type(self).__name__} doesn't support spawning successors"
        )

    def update(self, dt):
        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.alive]

    def visual_rect(self):
        """Физический rect, сдвинутый всеми активными эффектами."""
        r = self.rect.copy()
        for e in self.effects:
            dx, dy = e.offset()
            r = r.move(dx, dy)
        return r

    def draw(self, surface):
        self.renderer.draw(surface, self)