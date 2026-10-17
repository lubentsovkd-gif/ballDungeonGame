# Пользовательские настройки, сохраняются между запусками.
# Хранится: режим дисплея, размер окна, ограничитель кадров, биндинги.

import json
from pathlib import Path

from core.bindings import KeyBindings
from core.display import DisplayMode, DEFAULT_WINDOW_SIZE, WINDOW_SIZES
from settings import FPS, FPS_MIN, FPS_MAX


_PREFS_DIR = Path.home() / ".ballDungeon"
_PREFS_FILE = _PREFS_DIR / "settings.json"


class Preferences:
    def __init__(self):
        self.display_mode = DisplayMode.WINDOWED
        self.window_size = DEFAULT_WINDOW_SIZE
        self.fps = FPS
        self.bindings = KeyBindings().to_dict()
        self.tutorial_completed = False
        self._load()

    def save(self):
        _PREFS_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "display_mode": self.display_mode.value,
            "window_size": list(self.window_size),
            "fps": self.fps,
            "bindings": self.bindings,
            "tutorial_completed": self.tutorial_completed,
        }
        try:
            _PREFS_FILE.write_text(
                json.dumps(data, indent=2), encoding="utf-8"
            )
        except OSError:
            pass

    def _load(self):
        if not _PREFS_FILE.exists():
            return
        try:
            data = json.loads(_PREFS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return

        mode_value = data.get("display_mode")
        try:
            self.display_mode = DisplayMode(mode_value)
        except ValueError:
            pass

        size = data.get("window_size")
        if isinstance(size, (list, tuple)) and len(size) == 2:
            try:
                w, h = int(size[0]), int(size[1])
                if (w, h) in WINDOW_SIZES:
                    self.window_size = (w, h)
            except (TypeError, ValueError):
                pass

        fps = data.get("fps")
        if isinstance(fps, int) and FPS_MIN <= fps <= FPS_MAX:
            self.fps = fps

        self.bindings = KeyBindings.from_dict(data.get("bindings")).to_dict()

        flag = data.get("tutorial_completed")
        if isinstance(flag, bool):
            self.tutorial_completed = flag