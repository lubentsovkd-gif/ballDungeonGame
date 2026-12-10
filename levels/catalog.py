from dataclasses import dataclass, field
from typing import Callable, Dict
import pygame

from entities.block import RectBlock, TriangleBlock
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
from pathlib import Path


@dataclass(frozen=True)
class LevelSpec:
    name: str
    cols: int
    rows: int
    tile_size: int
    preset_file: str
    floor_texture: str = "rooms/floor.png"
    factories: Dict[str, Callable] = field(default_factory=dict)

    @property
    def pixel_size(self):
        return (
            self.cols * self.tile_size + 2 * WALL_THICKNESS,
            self.rows * self.tile_size + 2 * WALL_THICKNESS,
        )


def _rect_of(pos, cell_size):
    return pygame.Rect(
        pos[0] - cell_size // 2, pos[1] - cell_size // 2,
        cell_size, cell_size,
    )


def _slime(pos, cell_size, param=None):
    return Slime(pos, cell_size=cell_size)


def _boss_summoner(pos, cell_size, param=None):
    return SlimeSummoner(pos, cell_size=cell_size, config=boss_summoner)


def _block(pos, cell_size, param=None):
    return RectBlock(_rect_of(pos, cell_size), texture="wall_block.png")


def _triangle(pos, cell_size, param=None):
    return TriangleBlock(
        _rect_of(pos, cell_size),
        orientation=param or "nw",
        texture="wall_block.png",
    )


_COMMON = {
    "slime": _slime,
    "block": _block,
    "triangle": _triangle,
}


LEVELS = [
    LevelSpec(
        name="first",
        cols=ROOM_COLS, rows=ROOM_ROWS, tile_size=ROOM_TILE_SIZE,
        preset_file="first_room.txt",
        floor_texture="rooms/floor.png",  # базовая
        factories=dict(_COMMON),
    ),
    LevelSpec(
        name="boss",
        cols=BOSS_COLS, rows=BOSS_ROWS, tile_size=BOSS_TILE_SIZE,
        preset_file="boss_room.txt",
        floor_texture="rooms/floor.png",
        factories={**_COMMON, "summoner": _boss_summoner},
    ),
]


def build_level(spec, bounds):
    entries = load_preset(spec.preset_file)
    return build_room(
        bounds, spec.cols, spec.rows, spec.tile_size,
        entries, factories=spec.factories,
        floor_texture=spec.floor_texture,
    )

PRESETS_DIR = Path(__file__).parent / "presets"

ENDLESS_PRESETS: list[LevelSpec] = [
    LevelSpec(
        name="room_2",
        cols=ROOM_COLS,
        rows=ROOM_ROWS,
        tile_size=ROOM_TILE_SIZE,
        preset_file="room_2.txt",
        floor_texture="rooms/floor.png",
        factories=dict(_COMMON),
    ),
    LevelSpec(
        name="room_3",
        cols=ROOM_COLS,
        rows=ROOM_ROWS,
        tile_size=ROOM_TILE_SIZE,
        preset_file="room_3.txt",
        floor_texture="rooms/floor.png",
        factories=dict(_COMMON),
    ),
    LevelSpec(
        name="room_4",
        cols=ROOM_COLS,
        rows=ROOM_ROWS,
        tile_size=ROOM_TILE_SIZE,
        preset_file="room_4.txt",
        floor_texture="rooms/floor.png",
        factories=dict(_COMMON),
    ),
    LevelSpec(
        name="room_5",
        cols=ROOM_COLS,
        rows=ROOM_ROWS,
        tile_size=ROOM_TILE_SIZE,
        preset_file="room_5.txt",
        floor_texture="rooms/floor.png",
        factories=dict(_COMMON),
    ),
]