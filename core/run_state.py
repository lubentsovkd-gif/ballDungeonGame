from dataclasses import dataclass, field
from typing import List, Set
from items.item import Item
from settings import HERO_HP, MAX_BALLS, BALL_DAMAGE


@dataclass
class RunState:
    max_hp: int = HERO_HP
    hp: int = HERO_HP
    max_balls: int = MAX_BALLS
    ball_damage: float = BALL_DAMAGE
    items: List[Item] = field(default_factory=list)
    tutorial_seen: Set[str] = field(default_factory=set)

    # Данные из сейва
    save_id: str = ""
    hero_id: str = "warrior"
    hero_name: str = "Безымянный"
    seed: int = 0
    tutorial_completed: bool = False

    def add_ball(self): self.max_balls += 1

    def add_hp(self, amount): self.max_hp += amount; self.hp += amount

    def multiply_damage(self, factor): self.ball_damage *= factor