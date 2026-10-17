# Движение снаряда с субшагами. stop_at_y — опциональная Y-координата,
# при пересечении которой движение прерывается и функция возвращает True.
# Нужно потому, что иначе снаряд успевает отскочить от нижней стены
# до того, как внешняя проверка пола сработает, и бросок не завершится.

from systems.physics.broadphase import broadphase


def move_and_bounce(proj, dt, room, on_hit=None, stop_at_y=None):
    """Возвращает True, если снаряд пересёк stop_at_y по ходу движения."""
    distance = (proj.vel * dt).length()
    max_step = max(1.0, proj.radius * 0.5)
    steps = max(1, int(distance / max_step) + 1)
    step_dt = dt / steps

    for _ in range(steps):
        proj.pos += proj.vel * step_dt

        # Проверка пола — ДО разрешения блоков. Если снаряд сейчас
        # врежется в нижнюю стену, _resolve его оттолкнёт, и внешняя
        # проверка уже не сработает. Ловим раньше.
        if stop_at_y is not None and proj.pos.y + proj.radius >= stop_at_y:
            proj.pos.y = stop_at_y - proj.radius
            return True

        _resolve(proj, room, on_hit)

    return False


def _resolve(proj, room, on_hit):
    for block in room.blocks:
        if not block.is_alive():
            continue
        if not broadphase(proj, block):
            continue

        hit = block.collide_circle(proj)
        if hit is None:
            continue

        normal, penetration = hit
        proj.pos += normal * penetration
        proj.vel -= 2 * proj.vel.dot(normal) * normal

        applied = block.on_hit(proj.damage, -normal)
        if applied > 0 and on_hit is not None:
            killed = not block.is_alive()
            on_hit(block, applied, killed)