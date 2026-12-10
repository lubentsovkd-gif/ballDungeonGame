from dataclasses import dataclass

@dataclass
class SaveMeta:
    slot_id: str
    hero_id: str
    hero_name: str
    seed: int
    progress: float          # от 0.0 до 100.0 (заглушка для будущих ачивок)
    mode: str
    difficulty: str
    tutorial_completed: bool = False