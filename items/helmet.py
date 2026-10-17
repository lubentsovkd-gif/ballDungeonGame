from items.item import Item


def _apply(run):
    run.add_hp(5)


HELMET = Item(
    name="Шлем",
    texture="items/helmet.png",
    description="Выручает любого солдата, повышая живучесть.",
    apply_effect=_apply,
)