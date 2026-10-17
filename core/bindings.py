# Настройки управления. Хранит словарь action -> pygame key code.
# Не зависит от Preferences — сериализация на стороне Preferences.

from dataclasses import dataclass

import pygame


# Действия, которые можно переназначить. Значение — (дефолтная клавиша,
# человекочитаемое имя). Имя используется в настройках как заголовок строки.
ACTIONS = {
    "recall":   (pygame.K_SPACE,  "Возврат снарядов"),
    "interact": (pygame.K_SPACE,  "Взаимодействие"),
    "menu":     (pygame.K_ESCAPE, "Меню / назад"),
}


@dataclass
class KeyBindings:
    recall: int = pygame.K_SPACE
    interact: int = pygame.K_SPACE
    menu: int = pygame.K_ESCAPE

    def get(self, action):
        return getattr(self, action)

    def set(self, action, key):
        if action in ACTIONS:
            setattr(self, action, int(key))

    def to_dict(self):
        return {a: int(getattr(self, a)) for a in ACTIONS}

    @classmethod
    def from_dict(cls, data):
        b = cls()
        if not isinstance(data, dict):
            return b
        for action in ACTIONS:
            key = data.get(action)
            if isinstance(key, int):
                setattr(b, action, key)
        return b