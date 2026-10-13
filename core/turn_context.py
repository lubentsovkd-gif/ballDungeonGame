# Контекст хода врагов. Отдельный объект, а не просто room, потому что
# у хода есть собственное состояние: кто уже сдвинулся, какая группа
# обрабатывается. Позволит позже растянуть ход на кадры (паузы между
# группами, анимации атак по очереди) — для этого достаточно вести
# список групп здесь, а не в Room.

class TurnContext:
    def __init__(self, room, group):
        self.room = room
        self.group = group      # враги одной группы (одного типа)
        self.moved = set()      # блоки, которые уже сходили в этом ходу

    def mark_moved(self, block):
        self.moved.add(block)

    def is_moved(self, block):
        return block in self.moved