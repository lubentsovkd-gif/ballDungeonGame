# Снаряд-меч. Два состояния: летит (отскакивает от стен) и возвращается
# (летит по прямой к герою, сквозь стены).

from enum import Enum, auto
import math
import pygame

from systems import assets
import systems.physics as physics
from settings import (
    BALL_RADIUS, RETURN_SPEED, RETURN_HIT_DIST, BALL_IMG_SIZE, BALL_DAMAGE
)


class ProjState(Enum):
    # Enum — перечисление. auto() выдаёт уникальные числа автоматически.
    # Сравнивать состояния через `is` — быстрее и безопаснее, чем через ==.
    FLYING = auto()
    RETURNING = auto()


class Projectile:
    def __init__(self, pos, velocity, hero, radius=BALL_RADIUS, damage=BALL_DAMAGE):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(velocity)   # пикселей в секунду
        self.radius = radius
        self.hero = hero          # к кому возвращаться
        self.state = ProjState.FLYING
        self.alive = True         # False — снаряд удалится из списка
        self.damage = damage

    def update(self, dt, room):
        if self.state is ProjState.FLYING:
            # Отскоки от стен и блоков — вся физика в systems/physics.
            physics.move_and_bounce(self, dt, room)

            # Дошёл до нижней стены — переключаемся в режим возврата.
            if self.pos.y + self.radius >= self.hero.floor_y:
                self.state = ProjState.RETURNING
        else:
            # Летим по прямой к герою, игнорируя блоки.
            to_hero = self.hero.pos - self.pos
            d = to_hero.length()
            if d < RETURN_HIT_DIST:
                # Долетел — умираем и сообщаем герою «+1 в руку».
                self.alive = False
                self.hero.receive_ball()
            else:
                # Обновляем self.vel, чтобы draw() знал, куда смотрит меч.
                self.vel = to_hero / d * RETURN_SPEED
                self.pos += self.vel * dt

    def draw(self, surface):
        img = assets.image("sword.png", BALL_IMG_SIZE)
        if img is None:
            pygame.draw.circle(surface, (240, 220, 120), self.pos, self.radius)
            return

        # Поворот текстуры под направление полёта.
        # atan2(dy, dx) даёт угол в радианах, math.degrees переводит в градусы.
        # В экранных координатах ось Y растёт вниз, а pygame.transform.rotate
        # крутит ПРОТИВ часовой стрелки. Знак минус это учитывает.
        # Если базовая текстура меча смотрит вверх — вычитаем 90.
        angle = -math.degrees(math.atan2(self.vel.y, self.vel.x)) - 90
        rot = pygame.transform.rotate(img, angle)
        rect = rot.get_rect(center=self.pos)
        surface.blit(rot, rect)