import pygame

from core.scenes.widgets.text import wrap_text
from systems import assets


class ItemCard:
    def __init__(self, item, rect):
        self.item = item
        self.rect = pygame.Rect(rect)
        self._hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface):
        bg = (90, 80, 120) if self._hovered else (60, 52, 78)
        border = (220, 200, 140) if self._hovered else (140, 130, 160)
        pygame.draw.rect(surface, bg, self.rect, border_radius=12)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=12)

        name_font = assets.font(24)
        name_surf = name_font.render(self.item.name, True, (240, 220, 120))
        name_rect = name_surf.get_rect(
            center=(self.rect.centerx, self.rect.top + 28),
        )
        surface.blit(name_surf, name_rect)

        icon_size = 120
        icon = assets.image(self.item.texture, (icon_size, icon_size))
        icon_center = (self.rect.centerx, self.rect.centery - 10)
        if icon is not None:
            surface.blit(icon, icon.get_rect(center=icon_center))
        else:
            placeholder = pygame.Rect(0, 0, icon_size, icon_size)
            placeholder.center = icon_center
            pygame.draw.rect(surface, (100, 100, 100), placeholder)

        desc_font = assets.font(16)
        lines = wrap_text(
            self.item.description, desc_font, self.rect.width - 24,
        )
        line_h = 20
        y = self.rect.bottom - 20 - (len(lines) - 1) * line_h
        for line in lines:
            line_surf = desc_font.render(line, True, (200, 200, 200))
            line_rect = line_surf.get_rect(center=(self.rect.centerx, y))
            surface.blit(line_surf, line_rect)
            y += line_h