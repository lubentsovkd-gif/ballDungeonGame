# Герой. Владеет StyleTracker'ом и списком визуальных эффектов.
# Возвращает из update() bool — завершился ли бросок.
# Все базовые константы — в settings; scale переопределяет их для
# конкретной партии (например, уменьшение в босс-комнате).

import pygame

from entities.projectile import Projectile
from settings import (
    HERO_COLOR,
    MAX_BALLS, BALL_SPEED, SHOT_SPAWN_DELAY,
    HERO_RADIUS, HERO_IMG_SIZE, HERO_STAND_OFFSET, STYLE_ANCHOR_OFF_Y,
    BALL_RADIUS,
    AIM_BOUNCES, AIM_START_OFFSET, AIM_SPACING, AIM_DOT_RADIUS,
    AIM_MAX_DISTANCE,
    SCALE_NORMAL, HERO_HP, BALL_DAMAGE,
)
from systems import assets
from systems.effects import SlideSquash
from systems.renderers import StyleRankRenderer
from systems.styles import StyleDisplay, StyleTracker
from systems.aiming import AimDots


class Hero:
    def __init__(self, pos, floor_y, bounds=None,
                 max_balls=MAX_BALLS, scale=SCALE_NORMAL, hp=HERO_HP, max_hp=HERO_HP, ball_damage=BALL_DAMAGE):
        self.pos = pygame.Vector2(pos)
        self.floor_y = floor_y
        self.throw_hits = set()
        self.bounds = bounds
        self.max_balls = max_balls
        self.max_hp = hp
        self.hp = min(hp, max_hp)
        self.scale = scale
        self.ball_damage = ball_damage

        # Производные размеры — считаются один раз, чтобы не плодить
        # умножения по коду. Округление до int, минимум 1 px.
        self.hero_size = (
            max(4, int(HERO_IMG_SIZE[0] * scale)),
            max(4, int(HERO_IMG_SIZE[1] * scale)),
        )
        self.hero_radius = max(2, int(HERO_RADIUS * scale))
        self.stand_offset = max(2, int(HERO_STAND_OFFSET * scale))
        self.style_anchor_offset = max(2, int(STYLE_ANCHOR_OFF_Y * scale))
        self.ball_radius = max(2, int(BALL_RADIUS * scale))

        self.balls_in_hero = max_balls
        self.projectiles = []
        self.spawn_queue = []
        self.effects = []

        self._was_all_home = True
        self.style = StyleTracker(
            display=StyleDisplay(renderer=StyleRankRenderer())
        )

        self.aim = AimDots(
            bounces=AIM_BOUNCES,
            radius=self.ball_radius,
            spacing=max(2, int(AIM_SPACING * scale)),
            dot_radius=max(1, int(AIM_DOT_RADIUS * scale)),
            start_offset=max(4, int(AIM_START_OFFSET * scale)),
            max_distance=AIM_MAX_DISTANCE * scale,
        )

        self._moved_this_throw = False
        self._recall_cancelled_move = False

    def all_balls_home(self):
        return (self.balls_in_hero == self.max_balls
                and not self.projectiles
                and not self.spawn_queue)

    def draw_aim(self, surface, target, room):
        if not self.can_shoot():
            return
        self.aim.draw(surface, origin=self.pos, target=target, room=room)

    def can_shoot(self):
        return self.all_balls_home()

    def shoot(self, direction):
        if not self.can_shoot():
            return
        d = pygame.Vector2(direction)
        if d.length_squared() == 0:
            return
        d = d.normalize()

        self._moved_this_throw = False
        self._recall_cancelled_move = False

        self.style.begin_throw()
        self.throw_hits.clear()

        n = self.balls_in_hero
        self.balls_in_hero = 0

        origin = self.pos.copy()
        for i in range(n):
            delay = i * SHOT_SPAWN_DELAY
            self.spawn_queue.append((delay, origin, d * BALL_SPEED))

    def receive_ball(self):
        self.balls_in_hero = min(self.balls_in_hero + 1, self.max_balls)

    def recall_all(self):
        self._recall_cancelled_move = True
        for p in self.projectiles:
            p.recall()

        pending = len(self.spawn_queue)
        if pending:
            self.balls_in_hero = min(self.balls_in_hero + pending, self.max_balls)
            self.spawn_queue.clear()

    def update(self, dt, room):
        still_waiting = []
        for remaining, pos, vel in self.spawn_queue:
            remaining -= dt
            if remaining <= 0:
                self.projectiles.append(Projectile(
                    pos, vel, self,
                    radius=self.ball_radius,
                    damage=self.ball_damage,
                ))
            else:
                still_waiting.append((remaining, pos, vel))
        self.spawn_queue = still_waiting

        for p in self.projectiles:
            p.update(dt, room)
        self.projectiles = [p for p in self.projectiles if p.alive]

        self.style.update(dt)

        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.alive]

        now_home = self.all_balls_home()
        throw_ended = now_home and not self._was_all_home
        if throw_ended:
            self.style.end_throw()
        self._was_all_home = now_home

        return throw_ended

    def draw(self, surface):
        for p in self.projectiles:
            p.draw(surface)

        vr = self.visual_rect()

        img = assets.image("heroes/swordsman.png", self.hero_size)
        if img is None:
            pygame.draw.circle(surface, HERO_COLOR, vr.center, self.hero_radius)
        else:
            if vr.size != img.get_size():
                scaled = pygame.transform.scale(img, vr.size)
                surface.blit(scaled, vr.topleft)
            else:
                surface.blit(img, vr.topleft)

        self.style.draw(
            surface,
            anchor=(vr.centerx, vr.centery - self.style_anchor_offset),
        )

    def on_projectile_return_start(self, projectile):
        if self._recall_cancelled_move:
            return
        if self._moved_this_throw:
            return

        self._moved_this_throw = True

        new_x = projectile.pos.x
        if self.bounds is not None:
            new_x = max(self.bounds.left, min(self.bounds.right, new_x))
        old_x = self.pos.x
        self.pos = pygame.Vector2(new_x, self.floor_y - self.stand_offset)

        shift_x = new_x - old_x
        if shift_x != 0:
            self.effects.append(SlideSquash(shift_x=shift_x))

    def visual_rect(self):
        r = self._base_rect()
        for e in self.effects:
            r = e.modify_rect(r)
        return r

    def _base_rect(self):
        w, h = self.hero_size
        return pygame.Rect(
            self.pos.x - w // 2,
            self.pos.y - h // 2,
            w,
            h,
        )

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def register_hit(self, block):
        self.throw_hits.add(block)