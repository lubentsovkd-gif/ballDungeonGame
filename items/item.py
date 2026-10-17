# Один предмет. Поля — чистые данные. apply_effect — функция,
# которую предмет делает с состоянием забега при взятии. Хранится
# как поле, а не как метод, чтобы предметы оставались
# декларативными данными.

from dataclasses import dataclass
from typing import Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from core.run_state import RunState


@dataclass(frozen=True)
class Item:
    name: str
    texture: str
    description: str
    apply_effect: Callable[["RunState"], None]