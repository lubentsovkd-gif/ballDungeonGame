# Блок — база для всего, что стоит в комнате и участвует в коллизиях:
# стен, препятствий, врагов. Каждый подкласс сам знает, как проверять
# столкновение с кругом и как себя рисовать.

import pygame

import assets
from settings import BLOCK_COLOR


class Block:
    def __init__(self, rect, color=BLOCK_COLOR, texture=None, hp=None):
        # rect — AABB (axis-aligned bounding box). Используется для
        # быстрой проверки «может ли вообще быть столкновение» (broadphase).
        # Для прямоугольных блоков это и есть реальная форма.
        # Для круглых — квадрат, описывающий круг.

        self.rect = pygame.Rect(rect)
        self.color = color        # фолбэк-цвет, если нет текстуры
        self.texture = texture    # имя файла в textures/ или None
        self.solid = True         # можно ли сквозь него пролетать (пока всегда True)

        self.hp = hp
        self.max_hp = hp

    def collide_circle(self, circle):
        """Абстрактный метод. Должен вернуть (normal, penetration)
        или None, если столкновения нет.

        normal      — единичный Vector2, направленный НАРУЖУ из блока.
                      Для отражения снаряда: отражение идёт по этой нормали.
        penetration — на сколько пикселей круг «залез» в блок. Используется
                      чтобы вытолкнуть его наружу.

        circle — любой объект с полями pos (Vector2) и radius (число).
        Это может быть снаряд, будущий враг — что угодно круглое.
        """
        return None

    def is_alive(self):
        # Неуязвимый блок всегда жив. Обычный — пока hp > 0.
        return self.hp is None or self.hp > 0

    def on_hit(self, damage, impact_dir=None):
        """Вызывается физикой при столкновении снаряда с блоком.
        impact_dir — единичный Vector2, направленный ОТ снаряда к блоку
        (т.е. куда блок «толкает» удар). Может быть None, если направление
        не определено. Возвращает True, если блок ещё жив."""
        if self.hp is None:
            return True
        self.hp -= damage
        return self.hp > 0

    def update(self, dt):
        """Блоки по умолчанию статичны. Слайм переопределит для анимации."""
        pass

    def draw(self, surface):
        raise NotImplementedError

    def on_turn(self, room):
        """Вызывается комнатой при наступлении хода врагов.
        По умолчанию — ничего. Слайм, зомби и другие переопределяют.
        Room не знает, кто именно отреагирует, — просто шлёт сигнал."""
        pass


class RectBlock(Block):
    # Прямоугольный блок. Коллизия — «круг vs AABB».
    # Стандартный приём: найти ближайшую к центру круга точку прямоугольника,
    # и если расстояние до неё меньше радиуса — есть столкновение.

    def collide_circle(self, circle):
        # clamp центра круга в границы прямоугольника:
        # cx, cy — ближайшая к circle.pos точка прямоугольника
        cx = max(self.rect.left, min(circle.pos.x, self.rect.right))
        cy = max(self.rect.top,  min(circle.pos.y, self.rect.bottom))
        dx = circle.pos.x - cx
        dy = circle.pos.y - cy
        d2 = dx*dx + dy*dy        # квадрат расстояния (без корня — дешевле)

        if d2 >= circle.radius * circle.radius:
            return None           # расстояние больше радиуса — не столкнулись

        if d2 == 0:
            # Центр круга внутри прямоугольника. Нормаль не определена,
            # надо выталкивать по ближайшей грани.
            left   = circle.pos.x - self.rect.left
            right  = self.rect.right - circle.pos.x
            top    = circle.pos.y - self.rect.top
            bottom = self.rect.bottom - circle.pos.y
            m = min(left, right, top, bottom)
            # Выталкиваем по той оси, где круг ближе к выходу.
            # penetration здесь = radius + расстояние до грани, потому что
            # нам надо вынести не только тело, но и центр.
            if m == left:
                return pygame.Vector2(-1, 0), circle.radius + left
            if m == right:
                return pygame.Vector2(1, 0), circle.radius + right
            if m == top:
                return pygame.Vector2(0, -1), circle.radius + top
            return pygame.Vector2(0, 1), circle.radius + bottom

        # Обычный случай: круг снаружи, но касается прямоугольника.
        d = d2 ** 0.5                    # sqrt без math для скорости
        normal = pygame.Vector2(dx / d, dy / d)
        return normal, circle.radius - d

    def draw(self, surface):
        # Если есть текстура — растягиваем её под размер rect и блитим.
        # Если нет — рисуем цветной прямоугольник.
        img = assets.image(self.texture, self.rect.size) if self.texture else None
        if img is not None:
            surface.blit(img, self.rect.topleft)
        else:
            pygame.draw.rect(surface, self.color, self.rect)


class CircleBlock(Block):
    # Круглый блок. Коллизия «круг vs круг» — тривиальна:
    # если расстояние между центрами меньше суммы радиусов — столкнулись.

    def __init__(self, center, radius, color=BLOCK_COLOR, texture=None):
        center = pygame.Vector2(center)
        # AABB считаем сами — он нужен для broadphase в physics.
        rect = pygame.Rect(
            center.x - radius, center.y - radius, radius * 2, radius * 2
        )
        super().__init__(rect, color, texture)
        self.center = center
        self.radius = radius

    def collide_circle(self, circle):
        delta = circle.pos - self.center
        d = delta.length()
        r_sum = self.radius + circle.radius
        if d >= r_sum:
            return None
        if d == 0:
            # Центры совпали — нормаль любая, выталкиваем вверх.
            return pygame.Vector2(0, -1), r_sum
        # Нормаль — от центра блока к центру круга, нормированная.
        return delta / d, r_sum - d

    def draw(self, surface):
        img = assets.image(self.texture, (self.radius * 2, self.radius * 2)) if self.texture else None
        if img is not None:
            # get_rect(center=...) — получить прямоугольник картинки,
            # отцентрованный в точке. Удобнее, чем считать вручную.
            rect = img.get_rect(center=self.center)
            surface.blit(img, rect)
        else:
            pygame.draw.circle(surface, self.color, self.center, self.radius)