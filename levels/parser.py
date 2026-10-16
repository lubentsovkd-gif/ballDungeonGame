# Парсер пресетов комнат. Формат: одна строка — один объект
# в виде «тип-столбец-строка». Пустые строки и строки, начинающиеся
# с '#', игнорируются.
#
# При ошибке парсинга бросает PresetError с указанием файла и строки.
# Молча пропускать сломанную запись нельзя: пресет — данные уровня,
# ошибка в нём должна быть видна сразу, а не проявляться как
# «одного слайма на карте нет».

from dataclasses import dataclass
from pathlib import Path

from systems.assets.resource_path import resource_path


PRESETS_DIR = resource_path("levels/presets")


@dataclass(frozen=True)
class PresetEntry:
    type_name: str
    col: int
    row: int


class PresetError(Exception):
    pass


def load_preset(filename):
    """Прочитать файл из levels/presets/ и вернуть список PresetEntry."""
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
        if len(parts) != 3:
            raise PresetError(
                f"{source}:{lineno}: expected 'type-col-row', got {line!r}"
            )

        type_name = parts[0]
        try:
            col = int(parts[1])
            row = int(parts[2])
        except ValueError:
            raise PresetError(
                f"{source}:{lineno}: col and row must be integers, got {line!r}"
            )

        entries.append(PresetEntry(type_name, col, row))

    return entries