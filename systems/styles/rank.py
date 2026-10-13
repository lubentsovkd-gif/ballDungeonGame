# Уровни стиля и их пороги. Имя ранга в нижнем регистре + "_rank.png" —
# это имя файла в textures/styles/.

from enum import Enum


class Rank(Enum):
    NONE = 0
    D    = 0.1
    C    = 5
    B    = 25
    A    = 150
    S    = 1000
    SS   = 5000
    SSS  = 10000

    @property
    def filename(self):
        return f"{self.name.lower()}_rank.png"

    @classmethod
    def for_score(cls, score):
        """Наивысший ранг, порог которого score >=. NONE, если score < 1."""
        result = cls.NONE
        for rank in cls:
            if rank is cls.NONE:
                continue
            if score >= rank.value:
                result = rank
        return result