import math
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
        self.draw_body(surface, enemy)
        self.draw_overlay(surface, enemy)

    def draw_body(self, surface, enemy):
        vr = enemy.visual_rect()

        img = assets.image(enemy.texture, vr.size) if enemy.texture else None
        if img is not None:
            surface.blit(img, img.get_rect(center=vr.center))
        else:
            pygame.draw.rect(surface, enemy.color, vr)

        for e in enemy.effects:
            e.draw(surface, vr)

    def draw_overlay(self, surface, enemy):
        if enemy.max_hp is None:
            return
        vr = enemy.visual_rect()
        self._draw_hp(surface, enemy, vr)

    def _draw_hp(self, surface, enemy, rect):
        offset_y = getattr(enemy.config, "hp_offset_y", 0)
        label = str(max(0, math.ceil(enemy.hp)))
        center = (rect.centerx, rect.centery + offset_y)

        max_w = rect.width - 4
        size = self.hp_font_size
        font = assets.font(size)
        while size > 10 and font.size(label)[0] > max_w:
            size -= 2
            font = assets.font(size)

        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            outline = font.render(label, True, self.hp_outline)
            surface.blit(outline, outline.get_rect(
                center=(center[0] + dx, center[1] + dy)))

        text = font.render(label, True, self.hp_color)
        surface.blit(text, text.get_rect(center=center))