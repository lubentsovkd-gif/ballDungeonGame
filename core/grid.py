import random
from dataclasses import dataclass

import pygame

from core.tile import Tile


@dataclass(frozen=True)
class Cell:
    col: int
    row: int


class Grid:
    def __init__(self, bounds, cols, rows, tile_size):
        self.bounds = bounds
        self.cols = cols
        self.rows = rows
        self.tile_size = tile_size

        self.tiles = [[Tile.FLOOR for _ in range(rows)] for _ in range(cols)]
        self.occupant = [[None for _ in range(rows)] for _ in range(cols)]

    def cell_center(self, col, row):
        return (
            self.bounds.left + col * self.tile_size + self.tile_size // 2,
            self.bounds.top  + row * self.tile_size + self.tile_size // 2,
        )

    def cell_rect(self, col, row):
        return pygame.Rect(
            self.bounds.left + col * self.tile_size,
            self.bounds.top  + row * self.tile_size,
            self.tile_size, self.tile_size,
        )

    def world_to_cell(self, x, y):
        col = int((x - self.bounds.left) // self.tile_size)
        row = int((y - self.bounds.top)  // self.tile_size)
        return col, row

    def in_bounds(self, col, row):
        return 0 <= col < self.cols and 0 <= row < self.rows

    def set_tile(self, col, row, tile):
        if self.in_bounds(col, row):
            self.tiles[col][row] = tile

    def tile_at(self, col, row):
        if not self.in_bounds(col, row):
            return Tile.WALL
        return self.tiles[col][row]

    def occupy(self, col, row, block):
        if self.in_bounds(col, row):
            self.occupant[col][row] = block

    def release(self, col, row):
        if self.in_bounds(col, row):
            self.occupant[col][row] = None

    def occupant_at(self, col, row):
        if not self.in_bounds(col, row):
            return None
        return self.occupant[col][row]

    def is_free(self, col, row):
        if not self.in_bounds(col, row):
            return False
        if self.tiles[col][row] is not Tile.FLOOR:
            return False
        if self.occupant[col][row] is not None:
            return False
        return True

    def free_cells(self, col_range=None, row_range=None):
        if col_range is None:
            col_range = (0, self.cols - 1)
        if row_range is None:
            row_range = (0, self.rows - 1)
        result = []
        for col in range(col_range[0], col_range[1] + 1):
            for row in range(row_range[0], row_range[1] + 1):
                if self.is_free(col, row):
                    result.append(Cell(col, row))
        return result

    def random_free_cell(self, col_range=None, row_range=None):
        cells = self.free_cells(col_range, row_range)
        return random.choice(cells) if cells else None