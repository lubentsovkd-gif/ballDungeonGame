# Герой. Сейчас умеет только стрелять и «ловить» вернувшиеся снаряды.
# Передвижения пока нет — это следующий шаг.

import pygame

from systems import assets
from entities.projectile import Projectile
from settings import (
    BALL_SPEED, MAX_BALLS, HERO_RADIUS, HERO_COLOR, HERO_IMG_SIZE,
    SHOT_SPAWN_DELAY,
)


class Hero:
    def __init__(self, pos, floor_y, max_balls=MAX_BALLS):
        # pygame.Vector2 — удобный 2D-вектор с методами normalize(), length(),
        # rotate() и операторами +, -, *. Копируем входной pos, чтобы
        # не мутировать чужой объект.
        self.pos = pygame.Vector2(pos)
        self.floor_y = floor_y        # y, ниже которого снаряд считается «дошёл до пола»
        self.max_balls = max_balls    # сколько всего снарядов у героя
        self.balls_in_hero = max_balls  # сколько сейчас «в руке» (готовы к выстрелу)
        self.projectiles = []         # активные снаряды в полёте

        # Очередь отложенного спавна. Каждый элемент — (остаток_секунд, pos, vel).
        # Зачем: чтобы шары вылетали друг за другом с задержкой, а не веером.
        self.spawn_queue = []

    def all_balls_home(self):
        """Все снаряды «в руке»: ни в полёте, ни в очереди на спавн."""
        return (self.balls_in_hero == self.max_balls
                and not self.projectiles
                and not self.spawn_queue)

    def can_shoot(self):
        # Стрелять можно только когда все вернулись — тот же критерий.
        return self.all_balls_home()

    def shoot(self, direction):
        if not self.can_shoot():
            return
        d = pygame.Vector2(direction)
        if d.length_squared() == 0:
            # Кликнули ровно в центр героя — направление не определено.
            return
        d = d.normalize()             # единичный вектор направления

        n = self.balls_in_hero
        self.balls_in_hero = 0        # все «в руке» — теперь в очереди на вылет

        origin = self.pos.copy()      # копия, чтобы очередь не мутировала pos героя
        for i in range(n):
            # i-й шар появится через i * SHOT_SPAWN_DELAY секунд.
            # Направление у всех одинаковое — выстраиваются в линию.
            delay = i * SHOT_SPAWN_DELAY
            self.spawn_queue.append((delay, origin, d * BALL_SPEED))

    def receive_ball(self):
        # Вызывается снарядом, когда он вернулся в героя.
        # min(..., max_balls) — защита от переполнения.
        self.balls_in_hero = min(self.balls_in_hero + 1, self.max_balls)

    def update(self, dt, room):
        # 1) Тикаем очередь спавна.
        still_waiting = []
        for remaining, pos, vel in self.spawn_queue:
            remaining -= dt
            if remaining <= 0:
                # Время пришло — создаём настоящий снаряд.
                self.projectiles.append(Projectile(pos, vel, self))
            else:
                still_waiting.append((remaining, pos, vel))
        self.spawn_queue = still_waiting

        # 2) Обновляем все живые снаряды.
        for p in self.projectiles:
            p.update(dt, room)

        # 3) Списочное включение вместо цикла с del: чище и безопаснее.
        # Оставляем только тех, у кого alive == True.
        self.projectiles = [p for p in self.projectiles if p.alive]

    def draw(self, surface):
        for p in self.projectiles:
            p.draw(surface)

        # Сам герой. Если текстура не загрузилась — кружок-фолбэк.
        img = assets.image("swordsman.png", HERO_IMG_SIZE)
        if img is None:
            pygame.draw.circle(surface, HERO_COLOR, self.pos, HERO_RADIUS)
        else:
            # get_rect(center=...) — центрируем картинку на позиции.
            rect = img.get_rect(center=self.pos)
            surface.blit(img, rect)