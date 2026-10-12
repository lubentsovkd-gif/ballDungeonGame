# Главный класс Game — владелец игрового цикла.
# Его задача: принимать события, обновлять состояние и рисовать.
# Ничего больше. Логика героя — в Hero, комнаты — в Room.

import pygame

from entities.hero import Hero
from core.room import Room
from settings import W, H, FPS, BG, HUD_COLOR
from levels.first_room import build_first_room


class Game:
    def __init__(self):
        # pygame.init() инициализирует все подсистемы (video, sound, font...).
        # Обязательно до set_mode и до создания шрифтов.
        pygame.init()

        # set_mode создаёт окно и возвращает Surface — «холст», на который
        # мы рисуем. Размер — кортеж (ширина, высота).
        self.screen = pygame.display.set_mode((W, H))

        # Clock управляет временем. .tick(FPS) в цикле ждёт нужную паузу
        # и возвращает количество миллисекунд с прошлого вызова.
        self.clock = pygame.time.Clock()

        self.running = True

        # Шрифт для HUD'а. None означает дефолтный системный.
        # Второй аргумент — размер в пунктах.
        self.font = pygame.font.SysFont(None, 22)

        # Комната занимает весь экран.
        # Rect(0, 0, W, H) — прямоугольник от (0,0) размером W на H.
        self.room = build_first_room(pygame.Rect(0, 0, W, H))

        # Герой ставится по центру снизу, чуть выше нижней стены.
        # floor_y — это y-координата, на которой «земля». Передаём герою,
        # чтобы он знал, где снаряд считается «дошёл до пола».
        self.hero = Hero(
            pos=(self.room.screen_rect.centerx, self.room.floor_y - 30),
            floor_y=self.room.floor_y,
        )
        self._was_all_home = True

    def run(self):
        # Главный цикл. Пока running == True — крутимся.
        while self.running:
            # dt (delta time) — сколько секунд прошло с прошлого кадра.
            # Делим на 1000, потому что tick() возвращает миллисекунды,
            # а вся физика у нас в «px/сек».
            dt = self.clock.tick(FPS) / 1000.0

            self._events()         # 1. обработать ввод
            self._update(dt)       # 2. сдвинуть всё на dt
            self._draw()           # 3. отрисовать кадр

        # Корректно завершаем pygame.
        pygame.quit()

    def _events(self):
        # pygame.event.get() отдаёт список событий с прошлого кадра.
        # Если не вычитывать его целиком, окно может «зависнуть».
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                # Пользователь нажал крестик окна.
                self.running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                # Нажатие ESC — тоже выход.
                self.running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                # ЛКМ: e.pos — координаты курсора (x, y) в момент нажатия.
                # Стреляем в сторону курсора: вектор = точка_курсора - точка_героя.
                self.hero.shoot(pygame.Vector2(e.pos) - self.hero.pos)
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                # Принудительный возврат всех снарядов. Полезно, если мечи
                # застряли, бесконечно отскакивая между стенами.
                self.hero.recall_all()

    def _update(self, dt):
        throw_ended = self.hero.update(dt, self.room)
        self.room.update(dt)
        if throw_ended:
            self.room.enemy_turn()

    def _draw(self):
        # Порядок важен: сначала фон, потом объекты поверх него.
        self.screen.fill(BG)            # залить экран цветом (стереть прошлый кадр)
        self.room.draw(self.screen)     # фон комнаты + блоки
        self.hero.draw_aim(self.screen, pygame.mouse.get_pos(), self.room) # прицел
        self.hero.draw(self.screen)     # герой + его снаряды
        self._draw_hud()                # текст поверх всего
        # flip() показывает всё, что мы нарисовали за кадр. Без него — чёрный экран.
        pygame.display.flip()

    def _draw_hud(self):
        # font.render возвращает Surface с текстом.
        # True — сглаживание (антиалиасинг), HUD_COLOR — цвет текста.
        text = self.font.render(
            f"balls: {self.hero.balls_in_hero}/{self.hero.max_balls}    "
            f"[LMB] shoot   "
            f"[SPACE] recall    "
            f"[ESC] quit    ",
            True, HUD_COLOR,
        )
        # blit = «наложить картинку на поверхность». Второй аргумент — точка.
        self.screen.blit(text, (12, 8))