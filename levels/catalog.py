from dataclasses import dataclass, field
from typing import Callable, Dict

from enemies.slime import Slime
from enemies.slime_summoner import SlimeSummoner
from enemies.slime_summoner.summoner_config import boss_summoner
from levels.builder import build_room
from levels.parser import load_preset
from settings import (
    ROOM_COLS, ROOM_ROWS, ROOM_TILE_SIZE,
    BOSS_COLS, BOSS_ROWS, BOSS_TILE_SIZE,
    WALL_THICKNESS,
)


@dataclass(frozen=True)
class LevelSpec:
    name: str
    cols: int
    rows: int
    tile_size: int
    preset_file: str
    factories: Dict[str, Callable] = field(default_factory=dict)

    @property
    def pixel_size(self):
        return (
            self.cols * self.tile_size + 2 * WALL_THICKNESS,
            self.rows * self.tile_size + 2 * WALL_THICKNESS,
        )


def _slime(pos, cell_size):
    return Slime(pos, cell_size=cell_size)


def _boss_summoner(pos, cell_size):
    return SlimeSummoner(pos, cell_size=cell_size, config=boss_summoner)


LEVELS = [
    LevelSpec(
        name="first",
        cols=ROOM_COLS, rows=ROOM_ROWS, tile_size=ROOM_TILE_SIZE,
        preset_file="first_room.txt",
        factories={"slime": _slime},
    ),
    LevelSpec(
        name="boss",
        cols=BOSS_COLS, rows=BOSS_ROWS, tile_size=BOSS_TILE_SIZE,
        preset_file="boss_room.txt",
        factories={"slime": _slime, "summoner": _boss_summoner},
    ),
]


def build_level(spec, bounds):
    entries = load_preset(spec.preset_file)
    return build_room(
        bounds, spec.cols, spec.rows, spec.tile_size,
        entries, factories=spec.factories,
    )