# Трассировка луча через комнату. Использует тот же collide_circle,
# что и снаряд, — прицел показывает ровно то, что случится при выстреле.
#
# Ключевая особенность: пол не отскок, а конец траектории. Снаряд уходит
# в RETURNING, как только его нижняя грань касается floor_y, поэтому
# трассировка обязана остановиться там же — иначе покажет отскоки от
# нижней стены, которых в игре не будет.

import pygame

from systems.physics import broadphase


class _Probe:
    """Минимальный объект с .pos и .radius — всё, что нужно collide_circle."""
    __slots__ = ("pos", "radius")

    def __init__(self, radius):
        self.pos = pygame.Vector2()
        self.radius = radius


def trace_ray(start, direction, room, radius,
              max_distance=2000.0, bounces=0, step=4.0):
    """Возвращает polyline [Vector2, ...], начинающийся с start.
    Последняя точка — точка касания блока/пола или конец на пределе
    дальности.

    bounces — сколько отражений показать. 0 → только до первого блока
    или до пола, что случится раньше."""
    if direction.length_squared() == 0:
        return [pygame.Vector2(start)]

    d = pygame.Vector2(direction).normalize()
    pos = pygame.Vector2(start)
    floor_y = room.floor_y

    points = [pos.copy()]
    remaining = max_distance

    for _ in range(bounces + 1):
        traveled, normal, hit_pos = _march(
            pos, d, room, radius, remaining, step, floor_y,
        )
        points.append(hit_pos)
        remaining -= traveled

        # normal is None — либо упёрлись в пол, либо исчерпали дистанцию.
        # В обоих случаях дальше отскоков нет.
        if normal is None or remaining <= 0:
            break

        d = d - 2 * d.dot(normal) * normal
        pos = hit_pos + d * (step + 0.1)

    return points


def _march(pos, direction, room, radius, max_distance, step, floor_y):
    """Возвращает (пройденное_расстояние, normal|None, точка_касания).

    normal=None означает «здесь траектория кончается» — пол или предел
    дальности. normal=(nx,ny) — упёрлись в блок, можно отражать."""
    probe = _Probe(radius)
    traveled = 0.0

    while traveled < max_distance:
        traveled = min(traveled + step, max_distance)
        probe.pos = pos + direction * traveled

        # Пол — раньше блоков, потому что снаряд уходит в RETURNING
        # ровно в момент касания floor_y, ещё до коллизии с нижней стеной.
        # Срабатывает только когда летим вниз (direction.y > 0).
        if direction.y > 0 and probe.pos.y + radius >= floor_y:
            target_y = floor_y - radius
            # Линейно интерполируем точное касание пола — иначе
            # последняя точка окажется «внутри» пола на величину шага.
            t = (target_y - pos.y) / direction.y
            t = max(0.0, min(t, traveled))
            hit_pos = pos + direction * t
            return t, None, hit_pos

        # Блоки. Если за один шаг зацепили несколько — берём самый
        # глубокий: его нормаль точнее описывает поверхность.
        best_normal = None
        best_pen = 0.0
        for block in room.blocks:
            if not block.is_alive():
                continue
            if not broadphase(probe, block):
                continue
            hit = block.collide_circle(probe)
            if hit is None:
                continue
            normal, pen = hit
            if best_normal is None or pen > best_pen:
                best_normal = normal
                best_pen = pen

        if best_normal is not None:
            hit_pos = probe.pos - best_normal * best_pen
            return traveled, best_normal, hit_pos

    return max_distance, None, pos + direction * max_distance