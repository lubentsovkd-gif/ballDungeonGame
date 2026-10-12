import pygame

from core.room import Room
from entities.block import RectBlock
from enemies.slime import Slime
from settings import BLOCK_COLOR


def build_first_room(screen_rect):
    room = Room(screen_rect)
    cx, cy = screen_rect.centerx, screen_rect.centery

    room.spawn(Slime((cx - 160, cy - 20)))
    room.spawn(Slime((cx,       cy - 100)))
    room.spawn(Slime((cx + 160, cy - 20)))
    room.spawn(Slime((cx - 40,  cy + 80)))

    return room