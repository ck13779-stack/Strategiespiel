# -*- coding: utf-8 -*-
"""
Optische Gestaltung im Stil eines historischen Kartentisches:
- eine prozedural erzeugte Holzmaserungs-Textur fuer die Tischplatte,
- eine Pergament-Textur fuer die Kartenflaeche,
- eine Taschenuhr (reale Systemzeit + Spieljahr) fuer die linke obere
  Ecke des Tisches.

Alles hier ist reine Optik und hat keinen Einfluss auf die Spiellogik.
"""
import math
import random
import datetime

import pygame

WOOD_BASE = (90, 58, 38)
WOOD_DARK = (62, 38, 24)
WOOD_LIGHT = (112, 76, 50)

PARCHMENT_BASE = (223, 201, 160)
PARCHMENT_DARK = (196, 170, 125)
PARCHMENT_EDGE = (120, 86, 52)

BRASS_LIGHT = (214, 180, 104)
BRASS_DARK = (120, 92, 42)
WATCH_FACE = (238, 228, 200)
WATCH_INK = (60, 42, 26)


def generate_wood_texture(width, height, seed=1):
    """Holzmaserung: horizontale, leicht wellige Streifen in Brauntoenen
    plus ein paar dunklere 'Astloch'-Flecken. Wird einmal erzeugt und
    danach als fertige Flaeche wiederverwendet (guenstig fuers Zeichnen
    bei 30 Bildern pro Sekunde)."""
    rng = random.Random(seed)
    surface = pygame.Surface((width, height))
    surface.fill(WOOD_BASE)

    band_height = 10
    y = 0
    while y < height:
        shade = rng.uniform(-1, 1)
        r = max(0, min(255, int(WOOD_BASE[0] + shade * 22)))
        g = max(0, min(255, int(WOOD_BASE[1] + shade * 16)))
        b = max(0, min(255, int(WOOD_BASE[2] + shade * 10)))
        pygame.draw.rect(surface, (r, g, b), (0, y, width, band_height))
        y += band_height

    # Wellenlinien als Maserung
    for _ in range(26):
        y0 = rng.uniform(0, height)
        amp = rng.uniform(4, 14)
        freq = rng.uniform(0.01, 0.03)
        phase = rng.uniform(0, 6.283)
        shade = rng.choice([WOOD_DARK, WOOD_LIGHT])
        points = []
        for x in range(0, width + 1, 8):
            yy = y0 + amp * math.sin(freq * x + phase)
            points.append((x, yy))
        if len(points) > 1:
            pygame.draw.lines(surface, shade, False, points, 2)

    # ein paar Astloecher
    for _ in range(5):
        cx = rng.uniform(0.1, 0.9) * width
        cy = rng.uniform(0.1, 0.9) * height
        r = rng.uniform(5, 10)
        pygame.draw.ellipse(
            surface, WOOD_DARK,
            (cx - r, cy - r * 0.6, r * 2, r * 1.2),
        )
        pygame.draw.ellipse(
            surface, WOOD_BASE,
            (cx - r * 0.5, cy - r * 0.3, r, r * 0.6),
        )

    return surface


def generate_parchment_texture(width, height, seed=2):
    """Pergament-Textur: heller Grundton, feine Sprenkel und ein
    dunklerer, leicht unregelmaessiger Rand (angedeutete Alterung)."""
    rng = random.Random(seed)
    surface = pygame.Surface((width, height))
    surface.fill(PARCHMENT_BASE)

    for _ in range(width * height // 180):
        x = rng.uniform(0, width)
        y = rng.uniform(0, height)
        shade = rng.uniform(-1, 1)
        c = PARCHMENT_DARK if shade > 0 else (
            min(255, PARCHMENT_BASE[0] + 12),
            min(255, PARCHMENT_BASE[1] + 10),
            min(255, PARCHMENT_BASE[2] + 6),
        )
        pygame.draw.circle(surface, c, (int(x), int(y)), 1)

    border_rect = surface.get_rect()
    for i in range(6):
        inset = i * 3
        alpha_rect = border_rect.inflate(-inset * 2, -inset * 2)
        if alpha_rect.width <= 0 or alpha_rect.height <= 0:
            break
        pygame.draw.rect(surface, PARCHMENT_EDGE, alpha_rect, 1)

    return surface


class PocketWatch:
    """Eine gezeichnete Taschenuhr: zeigt die aktuelle Systemzeit (also
    automatisch die Zeitzone des Spielers) sowie, auf einem kleinen
    Anhaenger darunter, die aktuelle Jahreszahl im Spiel."""

    def __init__(self, center, radius):
        self.center = center
        self.radius = radius

    def _hand_end(self, angle_deg, length):
        rad = math.radians(angle_deg - 90)
        cx, cy = self.center
        return (cx + length * math.cos(rad), cy + length * math.sin(rad))

    def draw(self, surface, font_small, game_year):
        cx, cy = self.center
        r = self.radius

        # Kettenring oben an der Tischecke
        ring_center = (cx - r * 0.75, cy - r * 0.95)
        pygame.draw.circle(surface, BRASS_DARK, ring_center, 6, 2)
        pygame.draw.line(surface, BRASS_DARK, ring_center, (cx, cy - r), 2)

        # Gehaeuse (mehrere Ringe fuer einen leichten 3D-Eindruck)
        pygame.draw.circle(surface, BRASS_DARK, (cx, cy), r + 6)
        pygame.draw.circle(surface, BRASS_LIGHT, (cx, cy), r + 3)
        pygame.draw.circle(surface, BRASS_DARK, (cx, cy), r + 1, 2)
        pygame.draw.circle(surface, WATCH_FACE, (cx, cy), r)
        pygame.draw.circle(surface, WATCH_INK, (cx, cy), r, 2)

        # Stundenmarkierungen
        for i in range(12):
            angle = i * 30
            outer = self._hand_end(angle, r - 4)
            inner = self._hand_end(angle, r - (10 if i % 3 == 0 else 7))
            pygame.draw.line(surface, WATCH_INK, inner, outer, 2 if i % 3 == 0 else 1)

        now = datetime.datetime.now()
        hour_angle = (now.hour % 12 + now.minute / 60) * 30
        minute_angle = (now.minute + now.second / 60) * 6
        second_angle = now.second * 6

        pygame.draw.line(surface, WATCH_INK, (cx, cy), self._hand_end(hour_angle, r * 0.5), 3)
        pygame.draw.line(surface, WATCH_INK, (cx, cy), self._hand_end(minute_angle, r * 0.72), 2)
        pygame.draw.line(surface, (140, 40, 30), (cx, cy), self._hand_end(second_angle, r * 0.78), 1)
        pygame.draw.circle(surface, WATCH_INK, (cx, cy), 3)

        time_label = now.strftime("%H:%M")
        time_text = font_small.render(time_label, True, WATCH_INK)
        time_rect = time_text.get_rect(center=(cx, cy + r * 0.42))
        surface.blit(time_text, time_rect)

        # Anhaenger mit der Jahreszahl, wie ein kleines Schildchen am Kettenring
        tag_w, tag_h = r * 1.5, 22
        tag_rect = pygame.Rect(0, 0, tag_w, tag_h)
        tag_rect.center = (cx, cy + r + 20)
        pygame.draw.line(surface, BRASS_DARK, (cx, cy + r + 2), tag_rect.midtop, 2)
        pygame.draw.rect(surface, PARCHMENT_BASE, tag_rect, border_radius=4)
        pygame.draw.rect(surface, BRASS_DARK, tag_rect, 2, border_radius=4)
        year_text = font_small.render("Jahr {}".format(game_year), True, WATCH_INK)
        year_rect = year_text.get_rect(center=tag_rect.center)
        surface.blit(year_text, year_rect)

        return tag_rect.bottom
