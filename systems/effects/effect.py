# Контракт визуального эффекта. Минимум: update(dt), offset(), draw().
# offset() — сдвиг для спрайта (тряска). draw() — отрисовка поверх
# (вспышка). Пустые реализации по умолчанию — эффект может
# использовать только одно из двух.

class Effect:
    alive = True

    def update(self, dt):
        pass

    def offset(self):
        return (0, 0)

    def draw(self, surface, rect):
        pass