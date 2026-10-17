from dataclasses import dataclass


@dataclass(frozen=True)
class SummonerConfig:
    hp: int = 15
    texture: str = "enemies/slime_summoner.png"
    color: tuple = (160, 100, 200)
    hp_offset_y: int = -15


default_summoner = SummonerConfig()
boss_summoner = SummonerConfig(hp=1000)