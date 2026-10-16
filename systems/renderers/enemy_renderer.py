# Отрисовка врага: спрайт (или цветной прямоугольник), эффекты сверху,
# hp-цифра поверх всего. Никакой игровой логики.
#
# Размер спрайта совпадает с размером rect'а — то есть с клеткой.
# Враги в игровой логике занимают ровно одну клетку, спрайт это
# подтверждает. Никаких домножений на scale.

import pygame

from systems import assets
from systems.renderers.renderer import Renderer


class EnemyRenderer(Renderer):
    def __init__(self, hp_font_size=22, hp_color=(255, 240, 200),
                 hp_outline=(20, 20, 20)):
        self.hp_font_size = hp_font_size
        self.hp_color = hp_color
        self.hp_outline = hp_outline

    def draw(self, surface, enemy):
        vr = enemy.visual_rect()

        img = assets.image(enemy.texture, vr.size) if enemy.texture else None
        if img is not None:
            rect = img.get_rect(center=vr.center)
            surface.blit(img, rect)
        else:
            pygame.draw.rect(surface, enemy.color, vr)

        for e in enemy.effects:
            e.draw(surface, vr)

        if enemy.max_hp is not None:
            self._draw_hp(surface, enemy, vr)

    def _draw_hp(self, surface, enemy, rect):
        # hp_offset_y — часть конфига врага. Уже не умножается
        # на scale, потому что у врагов его больше нет.
        offset_y = getattr(enemy.config, "hp_offset_y", 0)
        font = assets.font(self.hp_font_size)
        label = str(max(enemy.hp, 0))
        center = (rect.centerx, rect.centery + offset_y)

        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            outline = font.render(label, True, self.hp_outline)
            surface.blit(outline, outline.get_rect(
                center=(center[0] + dx, center[1] + dy)))

        text = font.render(label, True, self.hp_color)
        surface.blit(text, text.get_rect(center=center))