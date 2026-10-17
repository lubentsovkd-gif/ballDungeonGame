# Билдер комнаты из пресета. Применяет PresetEntry к Room.
#   - "wall" → room.set_wall (тайл + RectBlock)
#   - остальные типы → фабрика из spec.factories
# Фабрика получает (pos, cell_size, param) — параметр из пресета,
# может быть None.

from core.room import Room


def build_room(bounds, cols, rows, tile_size, entries, factories,
               floor_texture="rooms/floor.png"):
    room = Room(bounds, cols, rows, tile_size, floor_texture=floor_texture)

    for entry in entries:
        if not room.grid.in_bounds(entry.col, entry.row):
            raise ValueError(
                f"preset entry out of bounds: "
                f"{entry.type_name}-{entry.col}-{entry.row} "
                f"(grid is {cols}x{rows})"
            )

        if entry.type_name == "wall":
            room.set_wall(entry.col, entry.row)
            continue

        factory = factories.get(entry.type_name)
        if factory is None:
            raise KeyError(
                f"no factory registered for preset type {entry.type_name!r}"
            )

        cx, cy = room.cell_center(entry.col, entry.row)
        block = factory((cx, cy), tile_size, entry.param)
        room.spawn_at(block, entry.col, entry.row)

    return room