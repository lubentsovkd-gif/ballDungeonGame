# Кратковременное смещение спрайта в заданном направлении, линейно затухает.

import pygame

from systems.effects.effect import Effect


class Shake(Effect):
    def __init__(self, direction, duration=0.18, amplitude=8):
        self.direction = pygame.Vector2(direction)
        if self.direction.length_squared() == 0:
            self.direction = pygame.Vector2(0, -1)
        else:
            self.direction = self.direction.normalize()
        self.duration = duration
        self.remaining = duration
        self.amplitude = amplitude
        self.alive = True

    def update(self, dt):
        self.remaining -= dt
        if self.remaining <= 0:
            self.alive = False

    def offset(self):
        progress = max(0.0, self.remaining / self.duration)
        d = self.direction * (self.amplitude * progress)
        return (d.x, d.y)