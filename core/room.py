import pygame

from core.grid import Grid
from core.tile import Tile
from core.turn_context import TurnContext
from entities.block import RectBlock
from settings import WALL_COLOR, WALL_THICKNESS, BG


class Room:
    def __init__(self, bounds, cols, rows, tile_size,
                 floor_texture="rooms/floor.png"):
        self.bounds = bounds
        grid_rect = bounds.inflate(-2 * WALL_THICKNESS, -2 * WALL_THICKNESS)
        self.grid = Grid(grid_rect, cols, rows, tile_size)
        self.blocks = []
        self._group_order = {}
        self._next_group_order = 0
        self.floor_texture = floor_texture
        self._build_border_walls()

    def _build_border_walls(self):
        r = self.bounds
        t = WALL_THICKNESS
        self.blocks += [
            RectBlock(pygame.Rect(r.left,   r.top,        r.width, t), WALL_COLOR),
            RectBlock(pygame.Rect(r.left,   r.bottom - t, r.width, t), WALL_COLOR),
            RectBlock(pygame.Rect(r.left,   r.top,        t, r.height), WALL_COLOR),
            RectBlock(pygame.Rect(r.right - t, r.top,     t, r.height), WALL_COLOR),
        ]

    def set_wall(self, col, row):
        if not self.grid.in_bounds(col, row):
            raise ValueError(f"set_wall out of bounds: ({col}, {row})")
        self.grid.set_tile(col, row, Tile.WALL)
        rect = self.grid.cell_rect(col, row)
        self.blocks.append(RectBlock(rect, WALL_COLOR))

    def spawn_at(self, block, col, row):
        if not self.grid.in_bounds(col, row):
            raise ValueError(f"spawn out of bounds: ({col}, {row})")
        if self.grid.tile_at(col, row) is not Tile.FLOOR:
            raise ValueError(f"spawn into non-floor cell: ({col}, {row})")
        if self.grid.occupant_at(col, row) is not None:
            raise ValueError(f"spawn into occupied cell: ({col}, {row})")

        cx, cy = self.grid.cell_center(col, row)
        block.rect.center = (cx, cy)
        self.grid.occupy(col, row, block)
        self.blocks.append(block)
        self._register_group(block)

    def _register_group(self, block):
        key = block.turn_group_key()
        if key is not None and key not in self._group_order:
            self._group_order[key] = self._next_group_order
            self._next_group_order += 1

    @property
    def interior_rect(self):
        return self.grid.bounds

    @property
    def floor_y(self):
        return self.grid.bounds.bottom

    @property
    def tile_size(self):
        return self.grid.tile_size

    def cell_center(self, col, row):
        return self.grid.cell_center(col, row)

    def enemy_turn(self, hero=None):
        groups = self._group_by_key()
        for key in sorted(groups, key=lambda k: self._group_order.get(k, 0)):
            members = groups[key]
            ctx = TurnContext(self, members, hero=hero)
            for b in members:
                b.on_turn(ctx)

    def _group_by_key(self):
        groups = {}
        for b in self.blocks:
            key = b.turn_group_key()
            if key is None:
                continue
            groups.setdefault(key, []).append(b)
        return groups

    def update(self, dt):
        for b in self.blocks:
            b.update(dt)

        alive = []
        for b in self.blocks:
            if b.is_alive():
                alive.append(b)
            else:
                self._release_occupant(b)
        self.blocks = alive

    def _release_occupant(self, block):
        for col in range(self.grid.cols):
            for row in range(self.grid.rows):
                if self.grid.occupant_at(col, row) is block:
                    self.grid.release(col, row)
                    return

    def draw(self, surface):
        from systems import assets

        bg = assets.image(self.floor_texture, self.bounds.size)
        if bg is not None:
            surface.blit(bg, self.bounds.topleft)
        else:
            pygame.draw.rect(surface, BG, self.bounds)

        for b in self.blocks:
            b.draw(surface)

        for b in self.blocks:
            b.draw_overlay(surface)