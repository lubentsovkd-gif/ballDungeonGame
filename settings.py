# Единое место для базовых констант проекта.

# --- логический холст ---
LOGICAL_W, LOGICAL_H = 1280, 720

FPS      = 60
FPS_MIN  = 30
FPS_MAX  = 240
FPS_STEP = 10

# --- цвета ---
BG          = (24, 20, 32)
WALL_COLOR  = (60, 52, 78)
BLOCK_COLOR = (150, 96, 64)
BALL_COLOR  = (240, 220, 120)
HERO_COLOR  = (120, 200, 180)
HUD_COLOR   = (200, 200, 200)

# --- сетка ---
# TILE_SIZE — референс: размер клетки обычной комнаты. Используется
# как единица измерения для hero при scale=1 (см. GameScene).
TILE_SIZE = 40

# Толщина стен-границ. Стены НЕ занимают клеток: сетка инсетится
# на эту толщину, клетка (0,0) не заезжает на стену.
WALL_THICKNESS = 16

# --- обычная комната ---
ROOM_COLS, ROOM_ROWS = 12, 16
ROOM_TILE_SIZE = 40

# --- босс-комната ---
# Клетки меньше (32 против 40), а самих клеток больше (20×20 против
# 12×16). Визуально комната крупнее, герой и враги мельче.
BOSS_COLS, BOSS_ROWS = 20, 20
BOSS_TILE_SIZE = 32

# --- герой ---
HERO_HP = 10
MAX_BALLS          = 3
BALL_SPEED         = 400
SHOT_SPAWN_DELAY   = 0.2
HERO_RADIUS        = 10
HERO_IMG_SIZE      = (96, 87)
HERO_STAND_OFFSET  = 22
STYLE_ANCHOR_OFF_Y = 68
SCALE_NORMAL = 1
HEART_CRITICAL_RATIO = 0.1

# --- снаряд ---
BALL_RADIUS      = 6
RETURN_SPEED     = 700
RETURN_HIT_DIST  = 12
BALL_IMG_SIZE    = (24, 24)
BALL_DAMAGE      = 10
BALL_ACCEL     = 75
BALL_MAX_SPEED = 1500

# --- прицел ---
AIM_BOUNCES      = 2
AIM_START_OFFSET = 30
AIM_SPACING      = 12
AIM_DOT_RADIUS   = 2
AIM_COLOR        = (220, 220, 255)
AIM_ALPHA        = 180
AIM_MAX_DISTANCE = 1500.0
AIM_STEP         = 4.0

# --- поведение врагов ---
TRAIN_TOLERANCE   = 20
BASE_ATTACK_ROWS = 2

# --- сундук между комнатами ---
CHEST_SIZE          = 128
CHEST_CARD_SIZE     = (220, 300)
CHEST_CARD_GAP      = 30
CHEST_ITEM_ICON     = 160