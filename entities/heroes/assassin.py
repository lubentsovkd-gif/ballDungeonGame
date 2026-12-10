from entities.heroes.base_hero import BaseHero

class Assassin(BaseHero):
    def __init__(self, *args, **kwargs):
        kwargs['texture'] = "heroes/swordsman.png" # заглушка
        super().__init__(*args, **kwargs)