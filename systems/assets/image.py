# Загрузка текстур. Кэш по (имя, размер): без него 4000×4000 картинка
# грузилась бы и ресайзилась каждый кадр.

import pygame

from systems.assets.resource_path import resource_path


TEXTURES_DIR = resource_path("textures")
_cache = {}


def image(name, size=None):
    key = (name, size)
    if key not in _cache:
        path = TEXTURES_DIR / name
        try:
            surf = pygame.image.load(str(path)).convert_alpha()
        except (pygame.error, FileNotFoundError):
            _cache[key] = None
            return None
        if size is not None:
            surf = pygame.transform.smoothscale(surf, size)
        _cache[key] = surf
    return _cache[key]
def clear_cache():
    """Сбросить кэш. Обязательно после pygame.display.set_mode():
    старые Surface привязаны к пиксельному формату предыдущего
    дисплея и рендерятся чёрными/битыми."""
    _cache.clear()