from items.item import Item
from items.crossbow import CROSSBOW
from items.helmet import HELMET
from items.sharpening_stone import SHARPENING_STONE

# Заранее заданный набор для обучающего сундука. Когда появится
# генератор наград — заменится на выбор из пула по редкости.
LEARNING_ITEMS = [CROSSBOW, HELMET, SHARPENING_STONE]

__all__ = [
    "Item", "CROSSBOW", "HELMET", "SHARPENING_STONE", "LEARNING_ITEMS",
]