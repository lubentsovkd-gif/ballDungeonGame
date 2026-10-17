# HUD: слева три индикатора (hp, урон, снаряды), справа — список
# предметов. Источник данных — RunState.

import pygame

from core.scenes.widgets import (
    HeartWidget, ItemListWidget, StatIconWidget,
)
from core.scenes.widgets.text import format_damage


MARGIN = 20
ICON_MAX_SIZE = 64
ICON_MIN_SIZE = 24
ICON_GAP = 12


class Hud:
    def __init__(self, room_bounds, run_state, canvas_size):
        self.room_bounds = room_bounds
        self.run_state = run_state

        cw, ch = canvas_size

        # Левая панель — три индикатора столбиком.
        left_panel_w = room_bounds.left
        icon_size = min(
            ICON_MAX_SIZE,
            max(ICON_MIN_SIZE, left_panel_w - 2 * MARGIN),
        )

        x = MARGIN
        y = MARGIN

        heart_rect = pygame.Rect(x, y, icon_size, icon_size)
        self.heart = HeartWidget(run_state, heart_rect)
        y += icon_size + ICON_GAP

        damage_rect = pygame.Rect(x, y, icon_size, icon_size)
        self.damage = StatIconWidget(
            texture="interface/damage_icon.png",
            get_value=lambda: format_damage(run_state.ball_damage),
            rect=damage_rect,
        )
        y += icon_size + ICON_GAP

        balls_rect = pygame.Rect(x, y, icon_size, icon_size)
        self.balls = StatIconWidget(
            texture="interface/balls_count_icon.png",
            get_value=lambda: str(run_state.max_balls),
            rect=balls_rect,
        )

        # Правая панель — предметы.
        right_panel_x = room_bounds.right
        right_panel_w = cw - right_panel_x
        items_rect = pygame.Rect(right_panel_x, 0, right_panel_w, ch)
        self.items = ItemListWidget(items_rect, run_state)

    def handle_event(self, event):
        self.items.handle_event(event)

    def update(self, dt):
        self.heart.update(dt)
        self.damage.update(dt)
        self.balls.update(dt)
        self.items.update(dt)

    def draw(self, surface):
        self.heart.draw(surface)
        self.damage.draw(surface)
        self.balls.draw(surface)
        self.items.draw(surface)