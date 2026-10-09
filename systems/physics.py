# Чистые функции физики. Никакого состояния — только принимают объекты
# и меняют их поля. Легко тестировать, легко переиспользовать для
# будущих врагов и подвижных объектов.

import pygame


def move_and_bounce(proj, dt, room):
    """Двигает снаряд на vel*dt, потом чинит все столкновения со стенами
    и блоками."""
    # 1) Просто двигаем на скорость * время. Классическая Эйлерова
    #    интеграция — для аркады более чем достаточно.
    proj.pos += proj.vel * dt

    # 2) Проверяем столкновения со всеми блоками комнаты.
    for block in room.blocks:
        # Мёртвых пропускаем: они ещё в списке до Room.update, но
        # бить их бессмысленно.
        if not block.is_alive():
            continue

        # Broadphase: если AABB'ы не пересекаются, точный тест не нужен.
        # Это экономит вызовы block.collide_circle().
        if not _broadphase(proj, block):
            continue

        hit = block.collide_circle(proj)
        if hit is None:
            continue

        normal, penetration = hit
        # Выталкиваем снаряд наружу на величину проникновения.
        proj.pos += normal * penetration

        # Отражаем скорость относительно нормали.
        # Формула отражения: v' = v - 2 * (v · n) * n
        # v · n — проекция скорости на нормаль (со знаком).
        # proj.vel.dot(normal) — скалярное произведение из pygame.Vector2.
        proj.vel -= 2 * proj.vel.dot(normal) * normal

        block.on_hit(proj.damage, -normal)

def _broadphase(circle, block):
    # Имя с подчёркиванием — соглашение Python: «внутренняя, не для импорта».
    # Строим AABB круга: квадрат со стороной 2r с центром в circle.pos.
    r = circle.radius
    aabb = pygame.Rect(
        circle.pos.x - r, circle.pos.y - r, r * 2, r * 2
    )
    # colliderect — быстрая проверка пересечения двух Rect'ов.
    return block.rect.colliderect(aabb)