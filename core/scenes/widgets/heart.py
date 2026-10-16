# Виджет сердца: показывает hp героя поверх текстуры. Следит
# за изменением hp — если уменьшилось, вешает HitFlash и Shake
# со случайным направлением. Вся визуальная часть — на общем
# Effect-движке, как у врагов.

import math
import random
import pygame

from systems import assets
from systems.effects import HitFlash, Shake


class HeartWidget:
    def __init__(self, hero, rect, font_size=22):
        self.hero = hero
        self.rect = pygame.Rect(rect)
        self.font_size = font_size
        self.effects = []
        self._last_hp = hero.hp

    def update(self, dt):
        # Детект урона: hp уменьшилось с прошлого кадра.
        if self.hero.hp < self._last_hp:
            self._on_damage()
        self._last_hp = self.hero.hp

        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.alive]

    def _on_damage(self):
        self.effects.append(HitFlash())
        # Случайное направление тряски — сердце дёргается «в какую-то
        # сторону», а не всегда в одну.
        angle = random.uniform(0, 2 * math.pi)
        self.effects.append(Shake((math.cos(angle), math.sin(angle))))

    def draw(self, surface):
        vr = self.rect.copy()
        for e in self.effects:
            vr = e.modify_rect(vr)

        img = assets.image("heart.png", vr.size)
        if img is not None:
            surface.blit(img, vr.topleft)
        else:
            pygame.draw.rect(surface, (200, 50, 50), vr)

        for e in self.effects:
            e.draw(surface, vr)

        self._draw_hp(surface, vr)

    def _draw_hp(self, surface, rect):
        font = assets.font(self.font_size)
        label = str(max(self.hero.hp, 0))
        center = rect.center

        # Контур из 4 копий — как у слаймов. Гарантирует читаемость
        # поверх любой текстуры сердца.
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            outline = font.render(label, True, (20, 20, 20))
            surface.blit(outline, outline.get_rect(
                center=(center[0] + dx, center[1] + dy)))

        text = font.render(label, True, (255, 240, 200))
        surface.blit(text, text.get_rect(center=center))