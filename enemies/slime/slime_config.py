from dataclasses import dataclass


@dataclass(frozen=True)
class SlimeConfig:
    hp: int = 5
    texture: str = "enemies/slime.png"
    color: tuple = (80, 200, 80)
    hp_offset_y: int = -15
    attack_damage: int = 1


default_slime = SlimeConfig()