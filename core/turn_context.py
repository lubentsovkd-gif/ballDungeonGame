class TurnContext:
    def __init__(self, room, group, hero=None):
        self.room = room
        self.group = group
        self.hero = hero
        self.moved = set()

    def mark_moved(self, block):
        self.moved.add(block)

    def is_moved(self, block):
        return block in self.moved