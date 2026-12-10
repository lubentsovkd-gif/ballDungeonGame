import pygame

from core.layout import centered_bounds
from core.scenes.scene import Scene
from core.scenes.widgets import Button, ItemCard
from core.scenes.widgets.dialogue_box import DialogueBox
from core.scenes.hud import Hud
from entities.heroes import get_hero_class
from items import LEARNING_ITEMS
from levels.catalog import LEVELS
from settings import (
    BG, CHEST_SIZE, CHEST_CARD_SIZE, CHEST_CARD_GAP,
    HERO_STAND_OFFSET, TILE_SIZE, WALL_THICKNESS,
)
from systems import assets
from events.tutorial import Dialogue, get_tutorial_lines


class ChestScene(Scene):
    def __init__(self, app, next_level_index):
        super().__init__(app)
        self.next_level_index = next_level_index
        self._opened = False
        self._canvas_size = app.logical_size

        w, h = self._canvas_size

        spec = LEVELS[next_level_index]
        self._room_bounds = centered_bounds(app.logical_size, spec.pixel_size)

        scale = spec.tile_size / TILE_SIZE
        floor_y = self._room_bounds.bottom - WALL_THICKNESS
        self._hero_pos = (
            self._room_bounds.centerx,
            floor_y - int(HERO_STAND_OFFSET * scale),
        )
        hero_cls = get_hero_class("warrior")
        self.hero = hero_cls(
            pos=self._hero_pos, floor_y=floor_y, scale=scale,
        )

        cw, ch = CHEST_CARD_SIZE
        total_w = 3 * cw + 2 * CHEST_CARD_GAP
        x0 = (w - total_w) // 2
        y0 = 230
        self._cards = [
            ItemCard(item, (x0 + i * (cw + CHEST_CARD_GAP), y0, cw, ch))
            for i, item in enumerate(LEARNING_ITEMS[:3])
        ]

        bw, bh = 220, 60
        self._skip_button = Button(
            ((w - bw) // 2, 560, bw, bh),
            "Пропустить", self._skip, font_size=24,
        )

        self.hud = Hud(self._room_bounds, app.run_state, self._canvas_size)

        self.dialogue = None
        self._pending_action = None
        self._enqueue_dialogue("chest_appeared")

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

        if not self._opened:
            if event.type == pygame.KEYDOWN and event.key == self.app.bindings.interact:
                self._open_chest()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._chest_rect().collidepoint(event.pos):
                    self._open_chest()
                    return
        else:
            if event.type == pygame.KEYDOWN and event.key == self.app.bindings.interact:
                self._skip()
                return
            for card in self._cards:
                if card.handle_event(event):
                    self._pick(card.item)
                    return
            self._skip_button.handle_event(event)

        self.hud.handle_event(event)

    def _open_chest(self):
        self._opened = True
        self._enqueue_dialogue("chest_opened")

    # --- действия ---

    def _pick(self, item):
        item.apply_effect(self.app.run_state)
        self.app.run_state.items.append(item)
        self._enqueue_dialogue("pick_item")
        if self.dialogue:
            self._pending_action = self._continue
        else:
            self._continue()

    def _skip(self):
        self._enqueue_dialogue("skip_item")
        if self.dialogue:
            self._pending_action = self._continue
        else:
            self._continue()

    def _continue(self):
        from core.scenes.game import GameScene
        self.app.scenes.switch_to(GameScene(self.app, self.next_level_index))

    # --- отрисовка ---

    def draw(self, surface):
        surface.fill(BG)
        self._draw_chest(surface)
        self.hero.draw(surface)

        if self._opened:
            for card in self._cards:
                card.draw(surface)
            self._skip_button.draw(surface)

        self.hud.draw(surface)

        if self.dialogue:
            key_name = pygame.key.name(self.app.bindings.interact).upper()
            box = DialogueBox(self.dialogue.current, key_name)
            box.draw(surface)

    def _chest_rect(self):
        w, _ = self._canvas_size
        cy = 60 + CHEST_SIZE // 2 if self._opened else self._canvas_size[1] // 2
        rect = pygame.Rect(0, 0, CHEST_SIZE, CHEST_SIZE)
        rect.center = (w // 2, cy)
        return rect

    def _draw_chest(self, surface):
        rect = self._chest_rect()
        img = assets.image("chest.png", rect.size)
        if img is not None:
            surface.blit(img, rect.topleft)
        else:
            pygame.draw.rect(surface, (120, 80, 40), rect)