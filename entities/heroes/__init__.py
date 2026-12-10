from entities.heroes.base_hero import BaseHero
from entities.heroes.warrior import Warrior
from entities.heroes.mage import Mage
from entities.heroes.assassin import Assassin

HERO_CLASSES = {
    "warrior": Warrior,
    "mage": Mage,
    "assassin": Assassin,
}

# Список для UI выбора персонажа.
# id, Отображаемое имя, Доступен ли
AVAILABLE_HEROES = [
    ("warrior", "Воин", True),
    ("mage", "Маг", False),
    ("assassin", "Ассасин", False),
]

def get_hero_class(hero_id):
    return HERO_CLASSES.get(hero_id, Warrior)