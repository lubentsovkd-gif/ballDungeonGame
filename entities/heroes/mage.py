from entities.heroes.base_hero import BaseHero

class Mage(BaseHero):
    def __init__(self, *args, **kwargs):
        kwargs['texture'] = "heroes/warrior.png" # заглушка
        super().__init__(*args, **kwargs)