# Отрисовка активной реплики: портрет слева, текст справа, подсказка
# снизу. Никакой логики — принимает строку, рисует.

import pygame

from core.scenes.widgets.text import wrap_text
from systems import assets


class DialogueBox:
    def __init__(self, text, interact_key_name):
        self.text = text
        self.interact_key_name = interact_key_name

    def draw(self, surface):
        w, h = surface.get_size()
        box_rect = pygame.Rect(40, h - 200, w - 80, 160)

        pygame.draw.rect(surface, (40, 35, 52), box_rect, border_radius=12)
        pygame.draw.rect(surface, (140, 130, 160), box_rect, 2,
                         border_radius=12)

        portrait = assets.image("enemies/assasin.png", (110, 110))
        if portrait:
            surface.blit(portrait, (box_rect.x + 24, box_rect.y + 24))

        font = assets.font(20)
        lines = wrap_text(self.text, font, box_rect.width - 180)
        y = box_rect.y + 24
        for line in lines:
            surf = font.render(line, True, (240, 240, 240))
            surface.blit(surf, (box_rect.x + 160, y))
            y += 28

        hint_font = assets.font(14)
        hint = hint_font.render(
            f"Нажмите {self.interact_key_name} или ЛКМ",
            True, (150, 150, 150),
        )
        surface.blit(
            hint,
            (box_rect.right - 24 - hint.get_width(), box_rect.bottom - 30),
        )