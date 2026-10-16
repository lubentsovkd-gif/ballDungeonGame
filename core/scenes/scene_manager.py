# Управляет активной сценой. switch_to вызывает on_exit у старой
# и on_enter у новой. Никакого стека — сцены переключаются плоско.

class SceneManager:
    def __init__(self, app):
        self.app = app
        self._current = None

    @property
    def current(self):
        return self._current

    def switch_to(self, scene):
        if self._current is not None:
            self._current.on_exit()
        self._current = scene
        scene.on_enter()

    def handle_events(self, events):
        for e in events:
            if self._current is not None:
                self._current.handle_event(e)

    def update(self, dt):
        if self._current is not None:
            self._current.update(dt)

    def draw(self, surface):
        if self._current is not None:
            self._current.draw(surface)