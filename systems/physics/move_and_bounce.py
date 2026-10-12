# Движение снаряда и разрешение столкновений с блоками комнаты.
# on_hit — опциональный callback (damage_applied: int, killed: bool).
# Вызывается только когда урон был реально применён (block был damageable).

from systems.physics.broadphase import broadphase


def move_and_bounce(proj, dt, room, on_hit=None):
    proj.pos += proj.vel * dt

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
            on_hit(applied, killed)