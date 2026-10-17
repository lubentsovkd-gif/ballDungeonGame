import math
import random
import pygame

from core.scenes.widgets.text import _fit_font
from settings import HEART_CRITICAL_RATIO
from systems import assets
from systems.effects import HitFlash, Shake


class HeartWidget:
    def __init__(self, hero, rect, font_size=22,
                 beat_bpm=120, beat_amplitude=0.15):
        self.hero = hero
        self.rect = pygame.Rect(rect)
        self.font_size = font_size
        self.beat_bpm = beat_bpm
        self.beat_amplitude = beat_amplitude

        self.effects = []
        self._last_hp = hero.hp
        self._beat_t = 0.0

    def update(self, dt):
        if self.hero.hp < self._last_hp:
            self._on_damage()
        self._last_hp = self.hero.hp

        # Накопитель времени для ритма. Крутится всегда, чтобы при
        # входе в критическое состояние сердце сразу попало в фазу,
        # а не начинало отсчёт с нуля и не давало паузу до первого удара.
        self._beat_t += dt

        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.alive]

    def _on_damage(self):
        self.effects.append(HitFlash())
        angle = random.uniform(0, 2 * math.pi)
        self.effects.append(Shake((math.cos(angle), math.sin(angle))))

    def _is_critical(self):
        if self.hero.max_hp <= 0:
            return False
        return self.hero.hp <= self.hero.max_hp * HEART_CRITICAL_RATIO

    def _beat_scale(self):
        """Множитель размера. 1.0 = не бьётся. Lub-dub: два удара
        в начале цикла, потом пауза."""
        if not self._is_critical():
            return 1.0

        cycle = 60.0 / self.beat_bpm          # длительность цикла, сек
        phase = (self._beat_t % cycle) / cycle  # 0..1

        # lub: 0.00..0.12 (первый, сильный)
        if phase < 0.12:
            local = phase / 0.12
            return 1.0 + self.beat_amplitude * math.sin(local * math.pi)

        # dub: 0.20..0.32 (второй, слабее)
        if 0.20 <= phase < 0.32:
            local = (phase - 0.20) / 0.12
            return 1.0 + self.beat_amplitude * 0.6 * math.sin(local * math.pi)

        return 1.0

    def draw(self, surface):
        scale = self._beat_scale()
        if scale != 1.0:
            w = max(1, int(self.rect.width * scale))
            h = max(1, int(self.rect.height * scale))
            base = pygame.Rect(0, 0, w, h)
            base.center = self.rect.center
        else:
            base = self.rect.copy()

        vr = base
        for e in self.effects:
            vr = e.modify_rect(vr)

        img = assets.image("interface/heart.png", vr.size)
        if img is not None:
            surface.blit(img, vr.topleft)
        else:
            pygame.draw.rect(surface, (200, 50, 50), vr)

        for e in self.effects:
            e.draw(surface, vr)

        self._draw_hp(surface, vr)

    def _draw_hp(self, surface, rect):
        # Формат "hp/max". Адаптивный шрифт — «10/10» влезает на 22pt,
        # «100/100» ужмётся до 14-16pt.
        label = f"{max(self.hero.hp, 0)}/{self.hero.max_hp}"
        font = _fit_font(label, rect.width - 4, base_size=self.font_size)
        center = rect.center

        color = (255, 100, 100) if self._is_critical() else (255, 240, 200)

        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            outline = font.render(label, True, (20, 20, 20))
            surface.blit(outline, outline.get_rect(
                center=(center[0] + dx, center[1] + dy)))

        text = font.render(label, True, color)
        surface.blit(text, text.get_rect(center=center))