from items.item import Item


def _apply(run):
    run.add_ball()


CROSSBOW = Item(
    name="Арбалет",
    texture="items/crossbow.png",
    description="Однозарядный арбалет. Добавляет снаряд.",
    apply_effect=_apply,
)