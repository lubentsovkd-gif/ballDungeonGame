from entities.heroes.base_hero import BaseHero

class Warrior(BaseHero):
    def __init__(self, *args, **kwargs):
        kwargs['texture'] = "heroes/swordsman.png"
        super().__init__(*args, **kwargs)