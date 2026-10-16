# Игровой HUD. Сейчас — только сердце в левой панели холста.
# Панель — пространство между краем холста и левой границей комнаты.
# HUD позиционируется относительно room.bounds, поэтому сам
# подстраивается при смене размера комнаты: узкая панель — сердце
# сжимается, широкая — растёт до стандартного размера.

import pygame

from core.scenes.widgets import HeartWidget


class Hud:
    MARGIN = 20
    HEART_MAX_SIZE = 64
    HEART_MIN_SIZE = 24

    def __init__(self, room_bounds, hero, canvas_height):
        self.room_bounds = room_bounds
        self.hero = hero

        # Левая панель: от 0 до левого края комнаты.
        panel_width = room_bounds.left

        # Сердце растёт до HEART_MAX_SIZE, но не выходит за панель.
        heart_size = min(
            self.HEART_MAX_SIZE,
            max(self.HEART_MIN_SIZE, panel_width - 2 * self.MARGIN),
        )

        heart_rect = pygame.Rect(
            self.MARGIN, self.MARGIN,
            heart_size, heart_size,
        )
        self.heart = HeartWidget(hero, heart_rect)

    def update(self, dt):
        self.heart.update(dt)

    def draw(self, surface):
        self.heart.draw(surface)