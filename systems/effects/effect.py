class Effect:
    alive = True

    def update(self, dt):
        pass

    def offset(self):
        return (0, 0)

    def modify_rect(self, rect):
        """Преобразовать rect для отрисовки. По умолчанию — сдвиг
        на величину offset(). Переопределяется теми эффектами,
        которые меняют размер (squash) или форму."""
        dx, dy = self.offset()
        return rect.move(dx, dy)

    def draw(self, surface, rect):
        pass