from enum import Enum

from settings import LOGICAL_W, LOGICAL_H


class DisplayMode(Enum):
    WINDOWED   = "windowed"
    BORDERLESS = "borderless"
    FULLSCREEN = "fullscreen"


WINDOW_SIZES = [
    (1280, 720),
    (1600, 900),
    (1920, 1080),
]

DEFAULT_WINDOW_SIZE = (LOGICAL_W, LOGICAL_H)