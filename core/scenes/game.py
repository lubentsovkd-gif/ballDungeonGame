# Игровая сцена. Принимает index уровня — этим покрывается и старт
# с первого, и переход ко второму после зачистки.
#
# Hero масштабируется относительно cell_size: в босс-комнате клетки
# меньше, значит hero тоже меньше. Правильный источник — сам уровень,
# через spec.tile_size.

import pygame

from core.scenes.scene import Scene
from core.scenes.hud import Hud
from entities.enemy import Enemy
from entities.hero import Hero
from levels.catalog import LEVELS, build_level
from settings import BG, HUD_COLOR, HERO_STAND_OFFSET, TILE_SIZE
from systems import assets


def _centered_bounds(canvas_size, room_size):
    cw, ch = canvas_size
    rw, rh = room_size
    return pygame.Rect(
        (cw - rw) // 2,
        (ch - rh) // 2,
        rw, rh,
    )


class GameScene(Scene):
    def __init__(self, app, level_index=0):
        super().__init__(app)
        self.level_index = level_index

        spec = LEVELS[level_index]
        self.spec = spec

        bounds = _centered_bounds(app.logical_size, spec.pixel_size)
        self.room = build_level(spec, bounds)

        # scale: 1.0 при tile_size == TILE_SIZE, меньше — при меньших
        # клетках (босс-комната). Все производные размеры Hero
        # вычисляются от scale, поэтому он автоматически уменьшается.
        scale = spec.tile_size / TILE_SIZE
        stand_offset = int(HERO_STAND_OFFSET * scale)

        self.hero = Hero(
            pos=(self.room.bounds.centerx,
                 self.room.floor_y - stand_offset),
            floor_y=self.room.floor_y,
            bounds=self.room.interior_rect,
            scale=scale,
        )

        self.hud = Hud(self.room.bounds, self.hero, app.logical_size[1])

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.app.quit()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            from core.scenes.menu import MenuScene
            self.app.scenes.switch_to(MenuScene(self.app))
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.hero.recall_all()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.hero.shoot(pygame.Vector2(event.pos) - self.hero.pos)

    def update(self, dt):
        throw_ended = self.hero.update(dt, self.room)
        self.room.update(dt)
        if throw_ended:
            self.room.enemy_turn(hero=self.hero)

        self.hud.update(dt)

        if throw_ended and self._is_cleared():
            self._go_to_next_level()

    def _is_cleared(self):
        return not any(
            isinstance(b, Enemy) and b.is_alive()
            for b in self.room.blocks
        )

    def _go_to_next_level(self):
        next_index = self.level_index + 1
        if next_index < len(LEVELS):
            self.app.scenes.switch_to(GameScene(self.app, next_index))
        else:
            from core.scenes.menu import MenuScene
            self.app.scenes.switch_to(MenuScene(self.app))

    def draw(self, surface):
        surface.fill(BG)
        self.room.draw(surface)

        mouse_logical = self.app.screen_to_logical(pygame.mouse.get_pos())
        self.hero.draw_aim(surface, mouse_logical, self.room)
        self.hero.draw(surface)

        self.hud.draw(surface)
        self._draw_debug(surface)

    def _draw_debug(self, surface):
        font = assets.font(20)
        text = font.render(
            f"[{self.spec.name} {self.level_index + 1}/{len(LEVELS)}]  "
            f"balls: {self.hero.balls_in_hero}/{self.hero.max_balls}  "
            f"[LMB] shoot  [SPACE] recall  [ESC] menu",
            True, HUD_COLOR,
        )
        surface.blit(text, (12, surface.get_height() - 30))