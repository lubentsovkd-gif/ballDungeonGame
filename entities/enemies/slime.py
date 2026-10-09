# Слайм — пока что неподвижный враг-препятствие, но с hp.
# Наследуется от RectBlock: коллизии и AABB уже готовы, добавляем
# только здоровье, вспышку при попадании и текст hp поверх спрайта.

import pygame

import assets
from entities.block import RectBlock
from settings import (
    SLIME_IMG_SIZE, SLIME_HP, HP_COLOR,
    HP_FONT_SIZE, HP_OFFSET_Y, HP_OUTLINE, SLIME_STEP, TRAIN_TOLERANCE, SLIME_SHAKE_AMPLITUDE, SLIME_SHAKE_DURATION,
)

FLASH_DURATION  = 0.1
FLASH_ALPHA     = 180

class Slime(RectBlock):
    def __init__(self, center, hp=SLIME_HP, texture="slime.png"):
        w, h = SLIME_IMG_SIZE
        rect = pygame.Rect(center[0] - w // 2, center[1] - h // 2, w, h)
        super().__init__(rect, color=(80, 200, 80), texture=texture, hp=hp)
        self.hit_flash = 0.0
        self.shake_dir = pygame.Vector2(0, 0)
        self.shake_t = 0.0

    def on_hit(self, damage, impact_dir=None):
        alive = super().on_hit(damage)
        self.hit_flash = FLASH_DURATION

        # impact_dir — нормаль удара, направленная ОТ снаряда К слайму.
        # physics передаёт её как -normal (normal смотрит от блока к снаряду).
        if impact_dir is not None and impact_dir.length_squared() > 0:
            self.shake_dir = pygame.Vector2(impact_dir).normalize()
        else:
            self.shake_dir = pygame.Vector2(0, -1)  # без направления — вверх

        self.shake_t = SLIME_SHAKE_DURATION
        return alive

    def on_turn(self, room):
        """Если я не хвост поезда — ничего не делаю, меня сдвинет хвост.
        Если хвост — двигаю весь поезд и оставляю за собой придатка."""
        if self._slime_above(room) is not None:
            # Надо мной есть другое звено — значит хвост выше меня.
            # Мой ход сделает он.
            return

        train = self._collect_train(room)
        head = train[-1]

        # Голова не пускает поезд сквозь нижнюю стену — весь поезд пропускает ход.
        if head.rect.bottom + SLIME_STEP > room.floor_y:
            return

        # Придаток появляется в старой позиции хвоста (это я).
        trail_hp = self.hp // 2
        if trail_hp > 0:
            room.spawn(Slime((self.rect.centerx, self.rect.centery), hp=trail_hp))

        for s in train:
            s.rect.y += SLIME_STEP

    def _slime_above(self, room):
        """Слайм, примыкающий ко мне сверху в моём же столбце, или None."""
        for b in room.blocks:
            if b is self or not isinstance(b, Slime):
                continue
            if self._is_connected(b, above=True):
                return b
        return None

    def _slime_below(self, room, node):
        """Слайм, примыкающий к node снизу в том же столбце, или None."""
        for b in room.blocks:
            if b is node or not isinstance(b, Slime):
                continue
            if node._is_connected(b, above=False):
                return b
        return None

    def _is_connected(self, other, above):
        """Проверка «мы в одном столбце и примыкаем по вертикали»."""
        same_column = abs(other.rect.centerx - self.rect.centerx) <= TRAIN_TOLERANCE
        if not same_column:
            return False
        if above:
            # other сверху: его нижняя грань касается моей верхней
            return abs(other.rect.bottom - self.rect.top) <= TRAIN_TOLERANCE
        # other снизу: его верхняя грань касается моей нижней
        return abs(other.rect.top - self.rect.bottom) <= TRAIN_TOLERANCE

    def _collect_train(self, room):
        """Собрать поезд, начиная с себя (хвоста) и спускаясь вниз,
        пока есть примыкающие звенья."""
        train = [self]
        current = self
        while True:
            below = self._slime_below(room, current)
            if below is None:
                break
            train.append(below)
            current = below
        return train

    def update(self, dt):
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)
        if self.shake_t > 0:
            self.shake_t = max(0.0, self.shake_t - dt)

    def _visual_rect(self):
        """Прямоугольник, по которому реально рисуем. Отличается от
        self.rect на величину тряски. Затухает линейно: в момент удара
        смещение максимальное, к концу — ноль."""
        if self.shake_t <= 0:
            return self.rect
        progress = self.shake_t / SLIME_SHAKE_DURATION  # 1.0 → 0.0
        offset = self.shake_dir * (SLIME_SHAKE_AMPLITUDE * progress)
        return self.rect.move(offset.x, offset.y)
    def draw(self, surface):
        # Не зовём super().draw() — он блитит по self.rect, а нам нужен
        # сдвинутый прямоугольник. Логика та же, что в RectBlock.draw,
        # но с учётом визуального смещения.
        vr = self._visual_rect()

        img = assets.image(self.texture, self.rect.size) if self.texture else None
        if img is not None:
            surface.blit(img, vr.topleft)
        else:
            pygame.draw.rect(surface, self.color, vr)

        # Вспышка — тоже по сдвинутому прямоугольнику, иначе она «оторвётся»
        # от спрайта при тряске.
        if self.hit_flash > 0:
            overlay = pygame.Surface(vr.size, pygame.SRCALPHA)
            alpha = int(FLASH_ALPHA * (self.hit_flash / FLASH_DURATION))
            overlay.fill((255, 255, 255, alpha))
            surface.blit(overlay, vr.topleft)

        # HP-цифра едет вместе со спрайтом — иначе она будет висеть
        # на месте, пока слайм дёргается. Передаём vr как якорь.
        self._draw_hp(surface, vr)

    def _draw_hp(self, surface, rect):
        font = assets.font(HP_FONT_SIZE)
        label = str(max(self.hp, 0))

        # Якорь — центр переданного прямоугольника (визуального, со сдвигом
        # от тряски), а не физического self.rect.
        center = (rect.centerx, rect.centery + HP_OFFSET_Y)

        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            outline = font.render(label, True, HP_OUTLINE)
            r = outline.get_rect(center=(center[0] + dx, center[1] + dy))
            surface.blit(outline, r)

        text = font.render(label, True, HP_COLOR)
        r = text.get_rect(center=center)
        surface.blit(text, r)
