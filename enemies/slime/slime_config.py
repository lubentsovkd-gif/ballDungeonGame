# Данные слайма. Один датакласс — одна сущность. Отдельный модуль,
# потому что может понадобиться в нескольких местах (генератор комнат,
# редактор уровней и т.д.) без притаскивания класса Slime.

from dataclasses import dataclass


@dataclass(frozen=True)
class SlimeConfig:
    hp: int = 5
    size: tuple = (72, 72)
    texture: str = "slime.png"
    color: tuple = (80, 200, 80)
    hp_offset_y: int = -20


default_slime = SlimeConfig()