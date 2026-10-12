# Движение снаряда и разрешение столкновений с блоками комнаты.

from systems.physics.broadphase import broadphase


def move_and_bounce(proj, dt, room):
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
        block.on_hit(proj.damage, -normal)