# Глобальные конфигурации, которые не зависят от сцены.

DIFFICULTIES = ["Легко", "Нормально", "Сложно"]

# --- забег ---
MAX_SEED_LEN = 9   # максимум цифр в сиде (до 999_999_999)

# --- портреты героев ---
# Шаблоны путей; {hero_id} подставляется в CharacterSelectScene._load_portrait().
# Порядок важен — берётся первый существующий файл.
HERO_PORTRAIT_PATHS = (
    "heroes/{hero_id}.png",
    "heroes/{hero_id}/portrait.png",
    "heroes/{hero_id}/idle.png",
    "heroes/{hero_id}/idle_0.png",
)