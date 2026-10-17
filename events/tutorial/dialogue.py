class Dialogue:
    def __init__(self, lines):
        self.lines = list(lines)
        self.index = 0

    @property
    def finished(self):
        return self.index >= len(self.lines)

    @property
    def current(self):
        return self.lines[self.index] if not self.finished else ""

    def advance(self):
        """Возвращает True, если остались ещё строки."""
        self.index += 1
        return not self.finished