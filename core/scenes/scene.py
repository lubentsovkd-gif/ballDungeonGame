# База для сцен. Сцена знает про app (чтобы менять дисплей,
# переключать сцены, выходить), но не знает про другие сцены.

class Scene:
    def __init__(self, app):
        self.app = app

    def on_enter(self):
        """Сцена стала активной. Опционально."""

    def on_exit(self):
        """Сцена перестаёт быть активной. Опционально."""

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass