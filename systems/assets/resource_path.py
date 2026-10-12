# Путь до ресурса, работающий и из PyCharm, и из собранного exe.
# В exe PyInstaller кладёт файлы из --add-data во временную папку
# sys._MEIPASS. В обычном запуске корень проекта — это директория
# на три уровня выше этого файла (systems/assets/... → корень).

import sys
from pathlib import Path


def resource_path(relative: str) -> Path:
    if hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent.parent
    return base / relative