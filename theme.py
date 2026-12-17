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


def generate_wood_texture(width, height, seed=1, detail=1.0):
    """Holzmaserung: horizontale, leicht wellige Streifen in Brauntoenen
    plus ein paar dunklere 'Astloch'-Flecken. Wird einmal erzeugt und
    danach als fertige Flaeche wiederverwendet (guenstig fuers Zeichnen
    bei 30 Bildern pro Sekunde). 'detail' kommt aus den Grafikoptionen
    und skaliert, wie viele Maserungslinien/Astloecher gezeichnet
    werden (niedriger = weniger Zeichenaufwand, einfacheres Bild)."""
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
    for _ in range(max(4, int(26 * detail))):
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
    for _ in range(max(1, int(5 * detail))):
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


def generate_parchment_texture(width, height, seed=2, detail=1.0):
    """Pergament-Textur: heller Grundton, feine Sprenkel und ein
    dunklerer, leicht unregelmaessiger Rand (angedeutete Alterung).
    'detail' (Grafikoptionen) skaliert die Sprenkeldichte."""
    rng = random.Random(seed)
    surface = pygame.Surface((width, height))
    surface.fill(PARCHMENT_BASE)

    for _ in range(max(0, int(width * height // 180 * detail))):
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


TOME_COVER = (74, 30, 24)
TOME_COVER_LIGHT = (104, 46, 36)
TOME_PAGES = (238, 228, 198)
TOME_CLASP = BRASS_LIGHT


def draw_closed_tome(surface, rect, font, label):
    """Zeichnet einen geschlossenen Folianten (Lederband mit Seitenkante
    und kleiner Schliesse) als anklickbares Symbol. Skaliert proportional
    zur uebergebenen Rechteckgroesse (passend zur Kaufmannswaage-Kachel
    daneben)."""
    pygame.draw.rect(surface, TOME_COVER, rect, border_radius=8)
    pygame.draw.rect(surface, TOME_COVER_LIGHT, rect, 2, border_radius=8)

    text = font.render(label, True, (226, 210, 180))
    text_rect = text.get_rect(midtop=(rect.centerx, rect.top + 8))
    surface.blit(text, text_rect)
    label_h = text_rect.height + 10

    book_w = rect.width * 0.5
    book_h = rect.height - label_h - rect.height * 0.14
    book_rect = pygame.Rect(0, 0, book_w, book_h)
    book_rect.center = (rect.centerx, rect.top + label_h + book_h / 2 + rect.height * 0.04)
    pygame.draw.rect(surface, (118, 84, 50), book_rect, border_radius=3)
    pygame.draw.rect(surface, (90, 62, 36), book_rect, 1, border_radius=3)

    pages_w = max(4, book_w * 0.14)
    pages_rect = pygame.Rect(book_rect.right - pages_w, book_rect.top + 3, pages_w, book_rect.height - 6)
    pygame.draw.rect(surface, TOME_PAGES, pages_rect)
    for i in range(3):
        ly = pages_rect.top + 3 + i * (pages_rect.height - 6) / 3
        pygame.draw.line(surface, (210, 198, 168), (pages_rect.left, ly), (pages_rect.right, ly))

    clasp_w = max(10, book_w * 0.16)
    clasp_rect = pygame.Rect(0, 0, clasp_w, clasp_w * 0.7)
    clasp_rect.center = (book_rect.centerx, book_rect.bottom - clasp_rect.height * 0.7)
    pygame.draw.rect(surface, TOME_CLASP, clasp_rect, border_radius=2)
    pygame.draw.rect(surface, BRASS_DARK, clasp_rect, 1, border_radius=2)


def draw_open_tome_background(surface, rect):
    """Hintergrund fuer den aufgeklappten Folianten: zwei Pergamentseiten
    mit einer Bundfalz in der Mitte."""
    pygame.draw.rect(surface, TOME_COVER, rect.inflate(16, 16), border_radius=8)
    pygame.draw.rect(surface, TOME_COVER_LIGHT, rect.inflate(16, 16), 2, border_radius=8)

    pygame.draw.rect(surface, PARCHMENT_BASE, rect, border_radius=3)
    pygame.draw.rect(surface, PARCHMENT_EDGE, rect, 1, border_radius=3)

    mid_x = rect.centerx
    for i in range(10):
        shade = max(0, 90 - i * 10)
        pygame.draw.line(
            surface, (max(0, PARCHMENT_EDGE[0] - shade), max(0, PARCHMENT_EDGE[1] - shade), max(0, PARCHMENT_EDGE[2] - shade)),
            (mid_x - i, rect.top), (mid_x - i, rect.bottom),
        )
        pygame.draw.line(
            surface, (max(0, PARCHMENT_EDGE[0] - shade), max(0, PARCHMENT_EDGE[1] - shade), max(0, PARCHMENT_EDGE[2] - shade)),
            (mid_x + i, rect.top), (mid_x + i, rect.bottom),
        )


NEWSPAPER_BASE = (214, 210, 196)
NEWSPAPER_DARK = (184, 180, 165)
NEWSPAPER_FOLD_SHADOW = (140, 136, 122)
NEWSPAPER_INK = (40, 36, 30)


def generate_newspaper_texture(width, height, seed=3, detail=1.0):
    """Eine gefaltete Zeitung: etwas kuehleres, grau-weisses Papier als
    Pergament, mit einer Faltung in der Mitte (Schattenverlauf) und
    angedeuteten Druckfarben-Sprenkeln. Text (Schlagzeilen/Meldungen)
    wird separat darueber gezeichnet, da er sich pro Runde aendert.
    'detail' (Grafikoptionen) skaliert die Sprenkeldichte."""
    rng = random.Random(seed)
    surface = pygame.Surface((width, height))
    surface.fill(NEWSPAPER_BASE)

    for _ in range(max(0, int(width * height // 140 * detail))):
        x = rng.uniform(0, width)
        y = rng.uniform(0, height)
        shade = rng.uniform(-1, 1)
        c = NEWSPAPER_DARK if shade > 0 else (
            min(255, NEWSPAPER_BASE[0] + 8),
            min(255, NEWSPAPER_BASE[1] + 8),
            min(255, NEWSPAPER_BASE[2] + 8),
        )
        pygame.draw.circle(surface, c, (int(x), int(y)), 1)

    # Mittelfalz mit Schattenverlauf
    mid_x = width // 2
    for i in range(16):
        alpha = max(0, 1 - i / 16)
        shade = tuple(
            int(NEWSPAPER_BASE[j] - (NEWSPAPER_BASE[j] - NEWSPAPER_FOLD_SHADOW[j]) * alpha)
            for j in range(3)
        )
        if mid_x - i >= 0:
            pygame.draw.line(surface, shade, (mid_x - i, 0), (mid_x - i, height))
        if mid_x + i < width:
            pygame.draw.line(surface, shade, (mid_x + i, 0), (mid_x + i, height))

    pygame.draw.rect(surface, (120, 114, 98), surface.get_rect(), 2)

    return surface


COIN_GOLD = (218, 178, 70)
COIN_GOLD_DARK = (160, 122, 36)
SHOP_WOOD = (96, 60, 34)
SHOP_WOOD_DARK = (70, 42, 22)
SHOP_COUNTER = (142, 94, 54)


def draw_scale_icon(surface, rect, font=None, label=None):
    """Zeichnet eine kleine Kaufmannswaage (Balkenwaage) als anklickbares
    Symbol auf einem hoelzernen Schildchen. Skaliert proportional zur
    uebergebenen Rechteckgroesse, damit sie zu anderen Kacheln (z. B.
    dem Folianten) in Groesse und Position passt."""
    pygame.draw.rect(surface, SHOP_WOOD, rect, border_radius=8)
    pygame.draw.rect(surface, SHOP_WOOD_DARK, rect, 2, border_radius=8)

    label_h = 0
    if label and font:
        text = font.render(label, True, (226, 210, 180))
        text_rect = text.get_rect(midtop=(rect.centerx, rect.top + 8))
        surface.blit(text, text_rect)
        label_h = text_rect.height + 10

    cx = rect.centerx
    top = rect.top + label_h + rect.height * 0.14
    base_y = rect.bottom - rect.height * 0.12
    beam_half = rect.width * 0.24

    pygame.draw.line(surface, BRASS_LIGHT, (cx, top), (cx, base_y), 3)
    pygame.draw.line(
        surface, BRASS_DARK,
        (cx - rect.width * 0.14, base_y), (cx + rect.width * 0.14, base_y), 4,
    )
    pygame.draw.circle(surface, BRASS_LIGHT, (cx, top), 4)

    beam_y = top
    left_x = cx - beam_half
    right_x = cx + beam_half
    pygame.draw.line(surface, BRASS_LIGHT, (left_x, beam_y), (right_x, beam_y), 2)

    pan_drop = rect.height * 0.16
    for pan_x in (left_x, right_x):
        pygame.draw.line(surface, BRASS_DARK, (pan_x - 6, beam_y), (pan_x, beam_y + pan_drop), 1)
        pygame.draw.line(surface, BRASS_DARK, (pan_x + 6, beam_y), (pan_x, beam_y + pan_drop), 1)
        pan_rect = pygame.Rect(0, 0, 16, 6)
        pan_rect.center = (pan_x, beam_y + pan_drop + 2)
        pygame.draw.arc(surface, BRASS_LIGHT, pan_rect, 3.4, 6.0, 2)


def draw_coin_stack(surface, rect, amount, font):
    """Ein kleiner Stapel Goldmuenzen mit der aktuellen Summe darunter,
    auf einer hoelzernen Plakette (damit die Schrift unabhaengig vom
    Kartenuntergrund darunter immer gut lesbar bleibt)."""
    pygame.draw.rect(surface, SHOP_WOOD, rect, border_radius=6)
    pygame.draw.rect(surface, SHOP_WOOD_DARK, rect, 2, border_radius=6)

    cx = rect.centerx
    base_y = rect.top + 34
    offsets = [(-2, 0), (3, -6), (-3, -12), (2, -18), (-1, -24)]
    coin_w, coin_h = 34, 11

    for i, (dx, dy) in enumerate(offsets):
        coin_rect = pygame.Rect(0, 0, coin_w, coin_h)
        coin_rect.center = (cx + dx, base_y + dy)
        pygame.draw.ellipse(surface, COIN_GOLD_DARK, coin_rect)
        inner = coin_rect.inflate(-5, -4)
        pygame.draw.ellipse(surface, COIN_GOLD, inner)
        if i == len(offsets) - 1:
            pygame.draw.ellipse(surface, (240, 214, 140), inner.inflate(-10, -5))

    text = font.render("{} Gold".format(amount), True, (236, 228, 210))
    text_rect = text.get_rect(midtop=(cx, rect.top + 40))
    surface.blit(text, text_rect)


def generate_shop_background(width, height, seed=15, detail=1.0):
    """Hintergrund fuer das aufgeklappte Handelsfenster im Stil eines
    Kraemerladens: hoelzerne Ladentheke, ein Regalbrett mit Saecken und
    Krügen als einfache Silhouetten. 'detail' (Grafikoptionen) skaliert
    die Anzahl der Regal-Gegenstaende und der Thekenmaserung."""
    rng = random.Random(seed)
    surface = pygame.Surface((width, height))
    surface.fill(SHOP_COUNTER)

    line_step = max(10, int(14 / max(0.3, detail)))
    for y in range(0, height, line_step):
        shade = rng.uniform(-1, 1)
        c = tuple(max(0, min(255, int(SHOP_COUNTER[i] + shade * 10))) for i in range(3))
        pygame.draw.line(surface, c, (0, y), (width, y), 2)

    shelf_y = int(height * 0.12)
    pygame.draw.rect(surface, SHOP_WOOD_DARK, (0, shelf_y, width, 10))
    pygame.draw.rect(surface, SHOP_WOOD, (0, shelf_y, width, 4))

    gap_scale = max(0.5, 1.6 - detail)  # weniger Detail -> groessere Luecken, weniger Gegenstaende
    item_x = 24
    while item_x < width - 40:
        kind = rng.choice(["sack", "jar", "jar"])
        if kind == "sack":
            w, h = rng.randint(34, 46), rng.randint(30, 40)
            sack_rect = pygame.Rect(item_x, shelf_y - h, w, h)
            pygame.draw.ellipse(surface, (134, 100, 62), sack_rect)
            pygame.draw.ellipse(surface, (100, 72, 42), sack_rect, 2)
            item_x += w + int(rng.randint(14, 26) * gap_scale)
        else:
            w, h = rng.randint(18, 26), rng.randint(22, 30)
            jar_rect = pygame.Rect(item_x, shelf_y - h, w, h)
            pygame.draw.rect(surface, (176, 170, 150), jar_rect, border_radius=4)
            pygame.draw.rect(surface, (120, 112, 92), jar_rect, 1, border_radius=4)
            lid_rect = pygame.Rect(item_x - 2, shelf_y - h - 5, w + 4, 7)
            pygame.draw.rect(surface, SHOP_WOOD_DARK, lid_rect, border_radius=2)
            item_x += w + int(rng.randint(14, 26) * gap_scale)

    pygame.draw.rect(surface, SHOP_WOOD_DARK, surface.get_rect(), 3)
    return surface


def draw_terrain_symbol(surface, center, scale, climate):
    """Zeichnet ein winziges, klimaabhaengiges Gelaendesymbol (Baeumchen,
    Grasbueschel, Duenenbogen, Schneekristall, Wellenlinie) - fuer eine
    natuerlichere, detailreichere Kartenoptik als reine Flaechenfarbe.
    'scale' ist die aktuelle Kartenzoomstufe (Pixel je Weltzeinheit),
    damit die Symbole beim Hineinzoomen mitwachsen."""
    cx, cy = center
    s = max(0.6, scale / 2.0)  # Basisgroesse, waechst mit dem Zoom

    if climate is None:  # Meeresfeld: kleine Wellenlinie
        w = 7 * s
        pts = [(cx - w, cy), (cx - w / 2, cy - 2 * s), (cx, cy), (cx + w / 2, cy - 2 * s), (cx + w, cy)]
        if w >= 1.5:
            pygame.draw.lines(surface, (150, 185, 210), False, pts, 1)
        return

    if climate in ("tropisch", "gemaessigt", "taiga"):
        trunk_h = 5 * s
        pygame.draw.line(surface, (90, 62, 34), (cx, cy), (cx, cy - trunk_h), max(1, int(s)))
        crown_color = {
            "tropisch": (24, 100, 36), "gemaessigt": (46, 120, 50), "taiga": (38, 78, 66),
        }[climate]
        pygame.draw.polygon(surface, crown_color, [
            (cx, cy - trunk_h - 7 * s), (cx - 5 * s, cy - trunk_h + 1 * s), (cx + 5 * s, cy - trunk_h + 1 * s),
        ])
    elif climate in ("savanne", "steppe"):
        color = (150, 140, 60) if climate == "savanne" else (138, 146, 76)
        for i in range(-1, 2):
            pygame.draw.line(
                surface, color,
                (cx + i * 3 * s, cy + 3 * s), (cx + i * 2 * s, cy - 4 * s), max(1, int(s)),
            )
    elif climate == "wueste":
        w = 8 * s
        rect = pygame.Rect(0, 0, w, 3 * s)
        rect.center = (cx, cy)
        pygame.draw.arc(surface, (195, 165, 95), rect, 3.5, 6.0, max(1, int(s)))
    elif climate == "arktisch":
        r = 3 * s
        for ang in (0, 60, 120):
            rad = math.radians(ang)
            dx, dy = math.cos(rad) * r, math.sin(rad) * r
            pygame.draw.line(surface, (225, 235, 240), (cx - dx, cy - dy), (cx + dx, cy + dy), max(1, int(s * 0.8)))


CITY_INK = (58, 42, 26)
CITY_STONE = (142, 134, 120)
CITY_STONE_DARK = (96, 90, 78)
CITY_ROOF = (120, 48, 40)


def draw_city_icon(surface, center, scale):
    """Ein kleines, gestaltetes Burg-Symbol fuer die Stadt einer
    Provinz: zwei Tuerme mit Zinnen und ein Torbau dazwischen. 'scale'
    ist die aktuelle Kartenzoomstufe, das Symbol waechst beim
    Hineinzoomen mit."""
    cx, cy = center
    s = max(0.9, scale / 1.8)

    base_w, base_h = 11 * s, 7 * s
    base_rect = pygame.Rect(0, 0, base_w, base_h)
    base_rect.midbottom = (cx, cy + 1 * s)
    pygame.draw.rect(surface, CITY_STONE, base_rect)
    pygame.draw.rect(surface, CITY_INK, base_rect, max(1, int(s * 0.4)))

    gate_w, gate_h = 3.4 * s, 4.2 * s
    gate_rect = pygame.Rect(0, 0, gate_w, gate_h)
    gate_rect.midbottom = base_rect.midbottom
    pygame.draw.rect(surface, CITY_INK, gate_rect, border_radius=max(1, int(s)))

    tower_w, tower_h = 4.4 * s, 10 * s
    for side in (-1, 1):
        tower_rect = pygame.Rect(0, 0, tower_w, tower_h)
        tower_rect.midbottom = (cx + side * base_w * 0.36, base_rect.top + 2 * s)
        pygame.draw.rect(surface, CITY_STONE_DARK, tower_rect)
        pygame.draw.rect(surface, CITY_INK, tower_rect, max(1, int(s * 0.4)))
        # Zinnen
        crenel_w = tower_w / 3.0
        for i in range(3):
            if i == 1:
                continue
            cr = pygame.Rect(0, 0, crenel_w * 0.7, 2 * s)
            cr.midbottom = (tower_rect.left + crenel_w * (i + 0.5), tower_rect.top + 1)
            pygame.draw.rect(surface, CITY_STONE_DARK, cr)
        # kleine Rot-Spitze als Dach
        roof_h = 3 * s
        pygame.draw.polygon(surface, CITY_ROOF, [
            (tower_rect.left, tower_rect.top + 1), (tower_rect.right, tower_rect.top + 1),
            (tower_rect.centerx, tower_rect.top - roof_h),
        ])


def draw_village_icon(surface, center, scale):
    """Ein kleines Haus-Symbol fuer ein Dorf: Giebeldach plus Wand."""
    cx, cy = center
    s = max(0.7, scale / 2.0)

    wall_w, wall_h = 6 * s, 4 * s
    wall_rect = pygame.Rect(0, 0, wall_w, wall_h)
    wall_rect.midbottom = (cx, cy + 1 * s)
    pygame.draw.rect(surface, (196, 176, 140), wall_rect)
    pygame.draw.rect(surface, CITY_INK, wall_rect, max(1, int(s * 0.35)))

    roof_h = 3.6 * s
    pygame.draw.polygon(surface, CITY_ROOF, [
        (wall_rect.left - 1 * s, wall_rect.top), (wall_rect.right + 1 * s, wall_rect.top),
        (wall_rect.centerx, wall_rect.top - roof_h),
    ])
    pygame.draw.polygon(surface, CITY_INK, [
        (wall_rect.left - 1 * s, wall_rect.top), (wall_rect.right + 1 * s, wall_rect.top),
        (wall_rect.centerx, wall_rect.top - roof_h),
    ], max(1, int(s * 0.3)))


def hex_corners(center, size):
    """Eckpunkte eines 'pointy-top'-Sechsecks (Spitze oben/unten) um
    'center' mit Mittelpunkt-zu-Ecke-Abstand 'size'."""
    cx, cy = center
    pts = []
    for i in range(6):
        angle = math.radians(60 * i - 30)
        pts.append((cx + size * math.cos(angle), cy + size * math.sin(angle)))
    return pts


def hex_layout_positions(row_lengths, size):
    """Positionen (relativ zum Mittelpunkt der gesamten Karte) fuer
    Sechseck-Felder, zeilenweise nach 'row_lengths' anordnet - durch die
    unterschiedliche Zeilenlaenge (schmal-breit-schmal) entsteht
    automatisch ein sechseckiger Gesamtumriss. Gibt eine flache Liste
    von (x, y) zurueck, in derselben Reihenfolge wie die Baufelder."""
    hex_w = math.sqrt(3) * size
    row_h = 1.5 * size
    total_h = (len(row_lengths) - 1) * row_h

    positions = []
    for r, length in enumerate(row_lengths):
        y = r * row_h - total_h / 2
        row_w = length * hex_w
        start_x = -row_w / 2 + hex_w / 2
        for c in range(length):
            positions.append((start_x + c * hex_w, y))
    return positions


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
