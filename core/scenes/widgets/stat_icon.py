# Универсальный виджет «иконка + значение по центру». Без состояния:
# каждый кадр берёт актуальное значение через get_value(). Для
# анимаций (вспышка, тряска) — HeartWidget как отдельный класс.

import pygame

from core.scenes.widgets.text import _fit_font
from systems import assets


class StatIconWidget:
    def __init__(self, texture, get_value, rect,
                 font_size=22, value_color=(255, 240, 200)):
        """
        texture     — имя файла в textures/.
        get_value   — callable() -> str. Что показать на иконке.
        rect        — прямоугольник иконки.
        """
        self.texture = texture
        self.get_value = get_value
        self.rect = pygame.Rect(rect)
        self.font_size = font_size
        self.value_color = value_color

    def update(self, dt):
        pass

    def draw(self, surface):
        img = assets.image(self.texture, self.rect.size)
        if img is not None:
            surface.blit(img, self.rect.topleft)
        else:
            pygame.draw.rect(surface, (100, 100, 100), self.rect)

        self._draw_value(surface, self.get_value())

    def _draw_value(self, surface, label):
        # Шрифт адаптивный — «100/100» или «1.33» влезают в 64px.
        font = _fit_font(label, self.rect.width - 6, base_size=self.font_size)
        center = self.rect.center

        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            outline = font.render(label, True, (20, 20, 20))
            surface.blit(outline, outline.get_rect(
                center=(center[0] + dx, center[1] + dy)))

        text = font.render(label, True, self.value_color)
        surface.blit(text, text.get_rect(center=center))