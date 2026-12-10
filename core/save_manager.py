import json
import uuid
from dataclasses import asdict
from pathlib import Path
from core.save_data import SaveMeta

_BALLDUNGEON_DIR = Path.home() / ".ballDungeon"
_SAVES_FILE = _BALLDUNGEON_DIR / "saves.json"


class SaveManager:
    @classmethod
    def load_all(cls) -> list[SaveMeta]:
        if not _SAVES_FILE.exists():
            return []
        try:
            data = json.loads(_SAVES_FILE.read_text(encoding="utf-8"))
            return [SaveMeta(**item) for item in data]
        except Exception:
            return []

    @classmethod
    def _save_all(cls, saves: list[SaveMeta]):
        _BALLDUNGEON_DIR.mkdir(parents=True, exist_ok=True)
        data = [asdict(s) for s in saves]
        try:
            _SAVES_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except OSError:
            pass

    @classmethod
    def create_save(cls, hero_id, hero_name, seed, mode, difficulty) -> SaveMeta:
        saves = cls.load_all()
        slot_id = str(uuid.uuid4())[:6]
        meta = SaveMeta(slot_id, hero_id, hero_name, seed, 0.0, mode, difficulty, False)
        saves.append(meta)
        cls._save_all(saves)
        return meta

    @classmethod
    def delete_save(cls, slot_id):
        saves = cls.load_all()
        saves = [s for s in saves if s.slot_id != slot_id]
        cls._save_all(saves)

    @classmethod
    def update_save(cls, meta: SaveMeta):
        saves = cls.load_all()
        for i, s in enumerate(saves):
            if s.slot_id == meta.slot_id:
                saves[i] = meta
                break
        cls._save_all(saves)