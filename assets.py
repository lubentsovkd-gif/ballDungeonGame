# Загрузчик текстур. Лежит в корне рядом с settings — это инфраструктура,
# не игровая логика.
#
# Особенности pygame, о которых легко забыть:
#   1. pygame.image.load() возвращает Surface. По умолчанию он в формате,
#      который медленно блитится. .convert()/.convert_alpha() перегоняет
#      его в формат экрана — быстрее рисуется. Но convert требует уже
#      созданного дисплея (pygame.display.set_mode), поэтому все загрузки
#      идут лениво — при первом вызове image().
#   2. transform.smoothscale — сглаженное масштабирование. Для больших
#      картинок, сжимаемых в мелкие (4000x4000 -> 32x32), даёт узнаваемую
#      форму, но мыло. transform.scale (nearest neighbor) даст шум.
import os
import sys
from pathlib import Path
import pygame

def resource_path(relative_path):
    """Возвращает абсолютный путь к ресурсу, учитывая, запущены мы как .exe или нет."""
    try:
        # PyInstaller создаёт временную папку и помещает её путь в _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Если мы не в exe (например, запуск из PyCharm), используем текущую папку
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# Путь до папки с текстурами. Path(__file__) — путь до этого файла,
# .parent — папка, где он лежит (корень проекта), / "textures" — подпапка.
TEXTURES_DIR = Path(__file__).parent / "textures"

# Кэш: (имя_файла, размер) -> Surface (или None, если файл не найден).
# Без кэша мы бы грузили 4000x4000 картинку и ресайзили её каждый кадр —
# это убило бы FPS.
_cache = {}

def image(name, size=None):
    """Загрузить текстуру из textures/. Кэшируется по (name, size).
    Если файла нет — вернёт None, чтобы вызывающий мог отрисовать фолбэк."""
    key = (name, size)
    if key not in _cache:
        # Собираем полный путь через Path, это надёжнее чем склеивание строк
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

_fonts = {}

def font(size):
    """Кэшированный системный шрифт. SysFont сам находит подходящий
    системный шрифт по имени None — обычно это дефолт pygame.
    Создание шрифта — не бесплатное, поэтому кэшируем."""
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont(None, size)
    return _fonts[size]