# Отрисовка одного ранга: спрайт из textures/styles/, с опциональной
# альфой (для fade-out) и смещением (для shake).

from systems import assets


class StyleRankRenderer:
    def __init__(self, size=(180, 150)):
        self.size = size

    def draw(self, surface, rank, anchor, alpha=255, offset=(0, 0)):
        img = assets.image(f"styles/{rank.filename}", self.size)
        if img is None:
            return

        if alpha < 255:
            img = img.copy()
            img.set_alpha(alpha)

        rect = img.get_rect(
            center=(anchor[0] + offset[0], anchor[1] + offset[1])
        )
        surface.blit(img, rect)