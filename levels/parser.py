# Парсер пресетов комнат. Формат: одна строка — один объект
# в виде «тип-столбец-строка» или «тип-столбец-строка-параметр».
# Параметр опционален — используется только теми фабриками, которым
# он нужен (например, ориентация треугольника).
#
# При ошибке бросает PresetError с указанием файла и строки.

from dataclasses import dataclass
from typing import Optional

from systems.assets.resource_path import resource_path


PRESETS_DIR = resource_path("levels/presets")


@dataclass(frozen=True)
class PresetEntry:
    type_name: str
    col: int
    row: int
    param: Optional[str] = None


class PresetError(Exception):
    pass


def load_preset(filename):
    path = PRESETS_DIR / filename
    if not path.exists():
        raise PresetError(f"preset not found: {path}")
    text = path.read_text(encoding="utf-8")
    return parse_preset_text(text, source=filename)


def parse_preset_text(text, source="<inline>"):
    entries = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        parts = [p.strip() for p in line.split("-")]
        if len(parts) not in (3, 4):
            raise PresetError(
                f"{source}:{lineno}: expected 'type-col-row[-param]', got {line!r}"
            )

        type_name = parts[0]
        try:
            col = int(parts[1])
            row = int(parts[2])
        except ValueError:
            raise PresetError(
                f"{source}:{lineno}: col and row must be integers, got {line!r}"
            )

        param = parts[3] if len(parts) == 4 else None
        entries.append(PresetEntry(type_name, col, row, param))

    return entries