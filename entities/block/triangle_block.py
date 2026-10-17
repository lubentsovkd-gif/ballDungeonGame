# Треугольный блок. Прямоугольный треугольник, вписанный в квадратную
# клетку. Диагональ соединяет противоположные углы квадрата.
#
# Ориентация — по тому, где прямой угол:
#   nw — top-left  (диагональ top-right ↔ bottom-left)
#   ne — top-right (диагональ top-left ↔ bottom-right)
#   sw — bottom-left  (диагональ top-left ↔ bottom-right)
#   se — bottom-right (диагональ top-right ↔ bottom-left)
#
# Коллизия круг-vs-треугольник: проверяем пересечение с каждой из
# трёх сторон. Если центр круга внутри треугольника — выталкиваем
# к ближайшей стороне.
#
# Отрисовка: текстура растягивается под клетку, поверх накладывается
# треугольная маска через BLEND_RGBA_MULT. Кэш на уровне класса:
# результат отрисовки зависит только от (текстура, размер, ориентация),
# а не от конкретного инстанса.

import pygame

from entities.block.block import Block
from settings import BLOCK_COLOR
from systems import assets


VALID_ORIENTATIONS = ("nw", "ne", "sw", "se")
_render_cache = {}


def triangle_points(rect, orientation):
    """Три вершины треугольника в мировых координатах."""
    if orientation == "nw":
        return [
            (rect.left, rect.top),
            (rect.right, rect.top),
            (rect.left, rect.bottom),
        ]
    if orientation == "ne":
        return [
            (rect.left, rect.top),
            (rect.right, rect.top),
            (rect.right, rect.bottom),
        ]
    if orientation == "sw":
        return [
            (rect.left, rect.top),
            (rect.left, rect.bottom),
            (rect.right, rect.bottom),
        ]
    return [
        (rect.right, rect.top),
        (rect.left, rect.bottom),
        (rect.right, rect.bottom),
    ]


class TriangleBlock(Block):
    def __init__(self, rect, orientation="nw",
                 color=BLOCK_COLOR, texture="wall_block.png"):
        if orientation not in VALID_ORIENTATIONS:
            raise ValueError(
                f"invalid triangle orientation {orientation!r}, "
                f"expected one of {VALID_ORIENTATIONS}"
            )
        super().__init__(rect, color=color, texture=texture)
        self.orientation = orientation

    def collide_circle(self, circle):
        pts = triangle_points(self.rect, self.orientation)
        if _point_in_triangle(circle.pos, pts):
            return self._resolve_inside(circle, pts)
        return self._resolve_edge(circle, pts)

    def _resolve_inside(self, circle, pts):
        best_pen = 0.0
        best_normal = None
        for i in range(3):
            a = pts[i]
            b = pts[(i + 1) % 3]
            closest, _ = _closest_on_segment(circle.pos, a, b)
            dx = circle.pos.x - closest[0]
            dy = circle.pos.y - closest[1]
            d = (dx * dx + dy * dy) ** 0.5
            if d < 0.0001:
                continue
            normal = pygame.Vector2(dx / d, dy / d)
            pen = circle.radius + d
            if pen > best_pen:
                best_pen = pen
                best_normal = normal
        if best_normal is None:
            return pygame.Vector2(0, -1), circle.radius
        return best_normal, best_pen

    def _resolve_edge(self, circle, pts):
        best_pen = 0.0
        best_normal = None
        for i in range(3):
            a = pts[i]
            b = pts[(i + 1) % 3]
            closest, _ = _closest_on_segment(circle.pos, a, b)
            dx = circle.pos.x - closest[0]
            dy = circle.pos.y - closest[1]
            d2 = dx * dx + dy * dy
            if d2 >= circle.radius * circle.radius:
                continue
            d = d2 ** 0.5
            normal = (pygame.Vector2(dx / d, dy / d)
                      if d > 0.0001 else pygame.Vector2(0, -1))
            pen = circle.radius - d
            if pen > best_pen:
                best_pen = pen
                best_normal = normal
        if best_normal is None:
            return None
        return best_normal, best_pen

    def draw(self, surface):
        img = self._get_rendered_texture()
        if img is not None:
            surface.blit(img, self.rect.topleft)
        else:
            pygame.draw.polygon(
                surface, self.color,
                triangle_points(self.rect, self.orientation),
            )

    def _get_rendered_texture(self):
        if not self.texture:
            return None
        key = (self.texture, self.rect.size, self.orientation)
        if key in _render_cache:
            return _render_cache[key]

        base = assets.image(self.texture, self.rect.size)
        if base is None:
            _render_cache[key] = None
            return None

        result = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        result.blit(base, (0, 0))

        mask = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        local = pygame.Rect(0, 0, *self.rect.size)
        pygame.draw.polygon(
            mask, (255, 255, 255, 255),
            triangle_points(local, self.orientation),
        )
        result.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        _render_cache[key] = result
        return result


# --- геометрические утилиты ---

def _point_in_triangle(p, pts):
    a, b, c = pts
    d1 = _sign(p, a, b)
    d2 = _sign(p, b, c)
    d3 = _sign(p, c, a)
    has_neg = d1 < 0 or d2 < 0 or d3 < 0
    has_pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (has_neg and has_pos)


def _sign(p, a, b):
    return (p.x - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p.y - b[1])


def _closest_on_segment(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return a, 0.0
    t = ((p.x - ax) * dx + (p.y - ay) * dy) / length2
    t = max(0.0, min(1.0, t))
    return (ax + dx * t, ay + dy * t), t