import pygame

from core.layout import centered_bounds
from core.scenes.scene import Scene
from core.scenes.hud import Hud
from core.scenes.widgets.dialogue_box import DialogueBox
from entities.enemy import Enemy
from entities.heroes import get_hero_class
from enemies.slime_summoner import SlimeSummoner
from levels.catalog import LEVELS, build_level
from settings import BG, HERO_STAND_OFFSET, TILE_SIZE
from systems import assets
from events.tutorial import Dialogue, get_tutorial_lines


class GameScene(Scene):
    def __init__(self, app, level_index=0):
        super().__init__(app)
        self.level_index = level_index
        spec = LEVELS[level_index]
        self.spec = spec


        bounds = centered_bounds(app.logical_size, spec.pixel_size)
        self.room = build_level(spec, bounds)

        scale = spec.tile_size / TILE_SIZE
        stand_offset = int(HERO_STAND_OFFSET * scale)

        run = app.run_state
        hero_cls = get_hero_class("warrior")  # в будущем отсюда можно брать run_state.hero_id
        self.hero = hero_cls(
            pos=(self.room.bounds.centerx, self.room.floor_y - stand_offset),
            floor_y=self.room.floor_y,
            bounds=self.room.interior_rect,
            max_balls=run.max_balls,
            scale=scale,
            hp=run.hp,
            max_hp=run.max_hp,
            ball_damage=run.ball_damage,
        )

        self.hud = Hud(self.room.bounds, run, app.logical_size)

        self.dialogue = None
        self._dead = False
        self._pending_action = None
        self._boss_first_throw_checked = False

        if self.level_index == 0:
            # Проверяем туториал на уровне сейва
            if not self.app.run_state.tutorial_completed:
                self._enqueue_dialogue("enter_first_room")
        elif self.level_index == 1:
            self._enqueue_dialogue("enter_boss")

    # --- диалоги ---

    def _enqueue_dialogue(self, key):
        if key in self.app.run_state.tutorial_seen:
            return
        lines = get_tutorial_lines(key, self.app.bindings)
        if lines:
            self.dialogue = Dialogue(lines)
            self.app.run_state.tutorial_seen.add(key)

    def _advance_dialogue(self):
        if self.dialogue and not self.dialogue.advance():
            self.dialogue = None
            if self._pending_action:
                action = self._pending_action
                self._pending_action = None
                action()

    # --- ввод ---

    def handle_event(self, event):
        if self._dead:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self._return_to_menu()
            return

        if self.dialogue:
            if event.type == pygame.KEYDOWN and event.key == self.app.bindings.interact:
                self._advance_dialogue()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._advance_dialogue()
                return
            return

        if event.type == pygame.QUIT:
            self.app.quit()
            return
        if event.type == pygame.KEYDOWN and event.key == self.app.bindings.menu:
            from core.scenes.menu import MenuScene
            self.app.scenes.switch_to(MenuScene(self.app))
            return
        if event.type == pygame.KEYDOWN and event.key == self.app.bindings.recall:
            self.hero.recall_all()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.hero.shoot(pygame.Vector2(event.pos) - self.hero.pos)
            return
        self.hud.handle_event(event)

    # --- логика ---

    def update(self, dt):
        if self._dead:
            return

        throw_ended = self.hero.update(dt, self.room)
        self.room.update(dt)
        if throw_ended:
            self.room.enemy_turn(hero=self.hero)

            if self.level_index == 0:
                self._enqueue_dialogue("first_enemy_turn")
            elif self.level_index == 1:
                if not self._boss_first_throw_checked:
                    self._boss_first_throw_checked = True
                    hit_summoner = any(
                        isinstance(b, SlimeSummoner) for b in self.hero.throw_hits
                    )
                    self._enqueue_dialogue(
                        "hit_summoner" if hit_summoner else "miss_summoner"
                    )

        self.app.run_state.hp = self.hero.hp
        self.hud.update(dt)

        if self.hero.hp <= 0:
            self._dead = True
            if self.level_index == 1:
                self._complete_tutorial()
            return

        if throw_ended and self._is_cleared():
            if self.level_index == 1:
                self._complete_tutorial()
            self._go_to_next_level()

    def _is_cleared(self):
        return not any(
            isinstance(b, Enemy) and b.is_alive()
            for b in self.room.blocks
        )

    def _go_to_next_level(self):
        next_index = self.level_index + 1
        if next_index < len(LEVELS):
            from core.scenes.chest import ChestScene
            self.app.scenes.switch_to(ChestScene(
                self.app, next_level_index=next_index,
            ))
        else:
            from core.scenes.menu import MenuScene
            self.app.scenes.switch_to(MenuScene(self.app))

    def _return_to_menu(self):
        from core.scenes.menu import MenuScene
        self.app.scenes.switch_to(MenuScene(self.app))

    # --- отрисовка ---

    def draw(self, surface):
        surface.fill(BG)
        self.room.draw(surface)

        mouse_logical = self.app.screen_to_logical(pygame.mouse.get_pos())
        self.hero.draw_aim(surface, mouse_logical, self.room)
        self.hero.draw(surface)
        self.hud.draw(surface)

        if self.dialogue:
            key_name = pygame.key.name(self.app.bindings.interact).upper()
            box = DialogueBox(self.dialogue.current, key_name)
            box.draw(surface)

        if self._dead:
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            surface.blit(overlay, (0, 0))
            font = assets.font(72)
            text = font.render("МЁРТВ", True, (200, 20, 20))
            surface.blit(text, text.get_rect(
                center=(surface.get_width() // 2, surface.get_height() // 2)))

    def _complete_tutorial(self):
        if self.app.run_state.tutorial_completed: return

        self.app.run_state.tutorial_completed = True
        # Обновляем сейв
        from core.save_manager import SaveManager
        saves = SaveManager.load_all()
        for s in saves:
            if s.slot_id == self.app.run_state.save_id:
                s.tutorial_completed = True
                SaveManager.update_save(s)
                break