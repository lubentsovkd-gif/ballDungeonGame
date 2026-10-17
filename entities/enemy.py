import pygame

from entities.block import RectBlock
from systems.effects import HitFlash, Shake, Squash, SlideSquash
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
        self.effects.append(HitFlash())
        self.effects.append(
            Shake(impact_dir if impact_dir is not None else (0, -1))
        )

    def turn_group_key(self):
        """Все враги одного типа ходят одной группой."""
        return type(self)

    def on_turn(self, context):
        if self.behavior is not None:
            self.behavior.on_turn(self, context)

    def on_moved(self, dx, dy):
        """Вызывается поведением после фактического сдвига rect.
        dx, dy — на сколько пикселей сдвинулись (знаки = направление).
        База:
          - вертикальный сдвиг → Squash (сползание вниз);
          - горизонтальный сдвиг → SlideSquash (переезд вбок);
          - без сдвига — ничего.
        Переопределяется, если врагу нужна другая реакция на ход."""
        if dy:
            self.effects.append(Squash(shift=dy))
        elif dx:
            self.effects.append(SlideSquash(shift_x=dx))

    def spawn_successor(self, hp):
        raise NotImplementedError(
            f"{type(self).__name__} doesn't support spawning successors"
        )

    def update(self, dt):
        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.alive]

    def visual_rect(self):
        """Физический rect, пропущенный через все активные эффекты.
        Renderer рисует именно по нему."""
        r = self.rect.copy()
        for e in self.effects:
            r = e.modify_rect(r)
        return r

    def draw(self, surface):
        self.renderer.draw_body(surface, self)

    def draw_overlay(self, surface):
        self.renderer.draw_overlay(surface, self)

    def attack(self, target_hero):
        pass