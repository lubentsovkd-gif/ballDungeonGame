# Визуализация прицела: мелкие точки вдоль polyline, посчитанной
# trace_ray. Все параметры — из settings (AIM_*). Снаружи обычно
# достаточно передать bounces, если хочется показать больше отскоков.

import pygame

from settings import (
    AIM_BOUNCES, AIM_START_OFFSET, AIM_SPACING, AIM_DOT_RADIUS,
    AIM_COLOR, AIM_ALPHA, AIM_MAX_DISTANCE, AIM_STEP,
    BALL_RADIUS,
)
from systems.aiming.ray_trace import trace_ray


class AimDots:
    def __init__(self,
                 bounces=AIM_BOUNCES,
                 radius=BALL_RADIUS,
                 spacing=AIM_SPACING,
                 dot_radius=AIM_DOT_RADIUS,
                 color=AIM_COLOR,
                 alpha=AIM_ALPHA,
                 max_distance=AIM_MAX_DISTANCE,
                 step=AIM_STEP,
                 start_offset=AIM_START_OFFSET):
        self.bounces = bounces
        self.radius = radius
        self.spacing = spacing
        self.dot_radius = dot_radius
        self.color = color
        self.alpha = alpha
        self.max_distance = max_distance
        self.step = step
        self.start_offset = start_offset

        self._dot_surf = None

    def draw(self, surface, origin, target, room):
        origin = pygame.Vector2(origin)
        target = pygame.Vector2(target)

        delta = target - origin
        if delta.length_squared() == 0:
            return
        direction = delta.normalize()

        if delta.length() <= self.start_offset:
            return
        start = origin + direction * self.start_offset

        points = trace_ray(
            start, direction, room,
            radius=self.radius,
            max_distance=self.max_distance,
            bounces=self.bounces,
            step=self.step,
        )

        self._draw_walk(surface, points)

    def _draw_walk(self, surface, points):
        dot = self._get_dot_surface()
        r = self.dot_radius
        for pos in self._walk(points, self.spacing):
            surface.blit(dot, (pos.x - r, pos.y - r))

    @staticmethod
    def _walk(points, spacing):
        if len(points) < 2:
            return
        for i in range(len(points) - 1):
            a = points[i]
            b = points[i + 1]
            seg = b - a
            length = seg.length()
            if length == 0:
                continue
            d = seg / length
            t = 0.0
            while t < length:
                yield a + d * t
                t += spacing
        yield points[-1]

    def _get_dot_surface(self):
        if self._dot_surf is None:
            size = self.dot_radius * 2
            self._dot_surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(
                self._dot_surf,
                (*self.color, self.alpha),
                (self.dot_radius, self.dot_radius),
                self.dot_radius,
            )
        return self._dot_surf