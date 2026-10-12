# Белая вспышка поверх спрайта, затухает линейно.

import pygame

from systems.effects.effect import Effect


class HitFlash(Effect):
    def __init__(self, duration=0.1, alpha=180, color=(255, 255, 255)):
        self.duration = duration
        self.remaining = duration
        self.alpha = alpha
        self.color = color
        self.alive = True

    def update(self, dt):
        self.remaining -= dt
        if self.remaining <= 0:
            self.alive = False

    def draw(self, surface, rect):
        progress = max(0.0, self.remaining / self.duration)
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        overlay.fill((*self.color, int(self.alpha * progress)))
        surface.blit(overlay, rect.topleft)