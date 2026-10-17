# Общие геометрические утилиты для сцен.

import pygame


def centered_bounds(canvas_size, room_size):
    """Прямоугольник комнаты, отцентрированный на логическом холсте."""
    cw, ch = canvas_size
    rw, rh = room_size
    return pygame.Rect(
        (cw - rw) // 2,
        (ch - rh) // 2,
        rw, rh,
    )