# База для рендереров. Контракт: draw(surface, entity).
# Наследники знают, как именно выглядит конкретный тип сущности.

class Renderer:
    def draw(self, surface, entity):
        raise NotImplementedError