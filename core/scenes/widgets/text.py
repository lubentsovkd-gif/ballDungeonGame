# Текстовые хелперы для виджетов. Оборачивание, подбор шрифта,
# форматирование чисел.

from systems import assets


def wrap_text(text, font, max_width):
    """Разбить текст по словам, чтобы каждая строка влезала в max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _fit_font(label, max_width, base_size=22, min_size=10):
    """Подобрать размер шрифта так, чтобы label влез в max_width.
    Идёт сверху вниз по base_size - 2 и останавливается на первом
    подходящем. Возвращает font."""
    size = base_size
    while size > min_size:
        font = assets.font(size)
        if font.size(label)[0] <= max_width:
            return font
        size -= 2
    return assets.font(min_size)


def format_damage(damage):
    """1.0 → '1', 1.1 → '1.1', 1.21 → '1.21', 1.331 → '1.33'.
    Округление до 2 знаков, без лишних нулей, целые — без дробной
    части."""
    rounded = round(damage, 2)
    if abs(rounded - round(rounded)) < 0.001:
        return str(int(round(rounded)))
    return f"{rounded:.2f}".rstrip("0").rstrip(".")