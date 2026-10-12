# Кэшированный системный шрифт. Создание SysFont не бесплатно,
# поэтому держим по одному экземпляру на размер.

import pygame


_cache = {}


def font(size):
    if size not in _cache:
        _cache[size] = pygame.font.SysFont(None, size)
    return _cache[size]