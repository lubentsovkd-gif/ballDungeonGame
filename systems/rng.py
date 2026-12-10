import random
from systems.name_generator import generate_hero_name

class RNG:
    def __init__(self, seed=None):
        self.seed = seed if seed is not None else random.randint(100000, 999999)
        self.random = random.Random(self.seed)

    def generate_hero_name(self, hero_id):
        return generate_hero_name(hero_id, self.random)

    # Заглушки для будущего
    def generate_room_layout(self):
        return "room_" + str(self.random.randint(1, 100))

    def generate_items(self, count):
        return ["crossbow", "helmet"][:count]