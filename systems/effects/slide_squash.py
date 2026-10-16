# Горизонтальный аналог Squash: слайм/герой уже в новой позиции,
# эффект визуально откатывает его назад и растягивает в направлении
# движения. Физический rect при этом не трогается — только отрисовка.
#
# Принцип тот же, что у Squash, но работает по X:
#   - на t=0 весь визуальный rect откатан к старой позиции (сдвиг = shift_x);
#   - в середине добавляется «пузырь» растяжения в направлении движения;
#   - на t=1 визуальный rect совпадает с физическим, растяжение 0.
# Лёгкое сжатие по Y делается как следствие растяжения по X —
# сохраняет «объём», как у слайма.

import math
import pygame

from systems.effects.effect import Effect


class SlideSquash(Effect):
    """
    Параметры:
        shift_x     — на сколько пикселей сущность сдвинулась по X.
                      Положительное = вправо. От знака зависит
                      направление отката и растяжения.
        duration    — длительность анимации, в секундах.
        stretch     — пиковое удлинение как доля от rect.width.
                      0.4 = спрайт растянется на 40% в ширину.
                      0 = только сдвиг-откат без растяжения.
        height_ratio — какая доля растяжения уходит в сжатие по Y.
                      0.5 = на каждый лишний пиксель ширины теряется
                      0.5 пикселя высоты. 0 = высота не меняется.
    """

    def __init__(self, shift_x, duration=0.3, stretch=0, height_ratio=0):
        self.shift_x = shift_x
        self.duration = duration
        self.stretch = stretch
        self.height_ratio = height_ratio
        self.remaining = duration
        self.alive = True

    def update(self, dt):
        self.remaining -= dt
        if self.remaining <= 0:
            self.alive = False

    def modify_rect(self, rect):
        # Нет сдвига — нет эффекта. Возвращаем как есть, чтобы не
        # плодить пустые преобразования.
        if self.shift_x == 0:
            return rect

        # t: 0 в начале, 1 в конце.
        t = 1.0 - max(0.0, self.remaining / self.duration)

        # Откат назад с ease-in-квадратом — как у Squash.
        # На t=0 даёт ровно shift_x, на t=1 — 0.
        back_offset = self.shift_x * (1.0 - t) ** 2

        # «Пузырь» растяжения: sin(t·π) = 0 на концах, максимум
        # посередине. Именно поэтому старт и финиш совпадают
        # с физическим rect, а середина «выпирает».
        stretch_extra = int(self.stretch * rect.width * math.sin(t * math.pi))

        new_w = rect.width + stretch_extra
        # Центр визуального rect'а отстаёт от физического на back_offset,
        # растяжение идёт симметрично от нового центра.
        new_left = rect.left - int(back_offset) - stretch_extra // 2

        # Лёгкое сжатие по Y — пропорционально растяжению по X.
        extra_h = int(stretch_extra * self.height_ratio)
        new_h = max(1, rect.height - extra_h)

        return pygame.Rect(
            new_left,
            rect.centery - new_h // 2,
            new_w,
            new_h,
        )