from items.item import Item


def _apply(run):
    run.multiply_damage(1.1)


SHARPENING_STONE = Item(
    name="Точильный камень",
    texture="items/sharpening_stone.png",
    description="Хорошая заточка позволяет резать врагов лучше.",
    apply_effect=_apply,
)