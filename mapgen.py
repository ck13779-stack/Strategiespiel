# -*- coding: utf-8 -*-
"""
Prozedurale Weltkarten-Generierung.

Erzeugt eine rechteckige "Welt" aus GRID_COLS x GRID_ROWS Feldern
(= 300 insgesamt), bei der ueber ein Kontinent-Rauschen und eine
Rangfolge nach "Landwert" genau LAND_PROVINCES Felder als Land und
der Rest als Meer festgelegt werden. Die Klimazone jeder Landprovinz
ergibt sich aus dem Breitengrad (Abstand zum Aequator, wie auf der
Erde) sowie einem zweiten Rauschfeld fuer Feuchtigkeit (unterscheidet
z. B. Wueste von Savanne, Steppe von gemaessigtem Wald).

Kein Zufall ohne Seed: Bei gleichem Seed entsteht immer dieselbe Welt,
inklusive Stadt- und Dorfnamen.
"""
import math
import random

from game_data import (
    GRID_COLS, GRID_ROWS, WORLD_W, WORLD_H, LAND_PROVINCES, SEA_PROVINCES,
    CLIMATES,
)

# Wie viele Zwischenpunkte eine Kante bekommt, um statt einer geraden
# Linie eine sanft geschwungene (bei Kuesten: deutlich gewelltere) Form
# zu erhalten. Wird auch von test_game.py verwendet, um zu pruefen,
# dass sich Nachbarprovinzen exakt dieselben Kantenpunkte teilen.
EDGE_SUBDIVISIONS = 4

CITY_START = [
    "Al", "Bel", "Cor", "Dun", "El", "Fen", "Gor", "Hel", "Is", "Jor",
    "Kel", "Lun", "Mor", "Nor", "Os", "Pel", "Quor", "Rav", "Sil", "Tor",
    "Ul", "Val", "Wen", "Yor", "Zan", "Bra", "Cres", "Dor", "Eis", "Fjor",
]
CITY_END = [
    "burg", "ton", "heim", "feld", "dorf", "stadt", "brueck", "wald",
    "hafen", "furt", "berg", "tal", "hausen", "ried", "au", "ach",
]
VILLAGE_END = [
    "weiler", "hof", "kate", "siedlung", "bach", "heim", "au", "furt",
    "gruen", "winkel",
]


def _make_noise_field(rng, n_components=6, scale=1.0):
    """Erzeugt ein einfaches, deterministisches 'Rauschfeld' als Summe
    weniger Sinuswellen mit zufaelligen Frequenzen/Phasen. Kein echtes
    Perlin-Rauschen, aber glatt genug fuer plausible Kontinentformen
    und braucht keine externen Bibliotheken."""
    components = []
    for _ in range(n_components):
        fx = rng.uniform(0.004, 0.018) * scale
        fy = rng.uniform(0.004, 0.018) * scale
        phase_x = rng.uniform(0, 6.283)
        phase_y = rng.uniform(0, 6.283)
        amp = rng.uniform(0.5, 1.0)
        components.append((fx, fy, phase_x, phase_y, amp))

    def field(x, y):
        import math
        total = 0.0
        for fx, fy, px, py, amp in components:
            total += amp * math.sin(fx * x + px) * math.cos(fy * y + py)
        return total

    return field


def _climate_for(dist_from_equator, moisture):
    """dist_from_equator: 0 (Aequator) bis 1 (Pol). moisture: 0 (trocken) bis 1 (feucht)."""
    if dist_from_equator < 0.12:
        return "tropisch"
    if dist_from_equator < 0.30:
        return "savanne" if moisture >= 0.5 else "wueste"
    if dist_from_equator < 0.55:
        return "gemaessigt" if moisture >= 0.5 else "steppe"
    if dist_from_equator < 0.78:
        return "taiga"
    return "arktisch"


def _generate_name(rng, start_list, end_list):
    return rng.choice(start_list) + rng.choice(end_list)


def _wavy_edge(p1, p2, rng, amplitude, n=EDGE_SUBDIVISIONS):
    """Gibt eine Punktliste von p1 nach p2 zurueck, die statt einer
    geraden Linie einer sanften, zufaelligen Welle folgt (Amplitude 0
    ergibt eine gerade Linie). Die Welle beginnt/endet exakt in p1/p2,
    damit Nachbarprovinzen an dieser Kante weiterhin luecken- und
    versatzlos aneinanderstossen. 'n' (Anzahl Zwischenpunkte) kommt aus
    den Grafikoptionen: mehr Punkte = glattere, detailreichere Kuesten."""
    if amplitude <= 0 or n <= 0:
        return [p1, p2]
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return [p1, p2]
    nx, ny = -dy / length, dx / length  # Normalenvektor (senkrecht zur Kante)
    phase = rng.uniform(0, 2 * math.pi)
    freq = rng.uniform(1.0, 2.1)
    points = [p1]
    for i in range(1, n + 1):
        t = i / (n + 1)
        base_x = p1[0] + dx * t
        base_y = p1[1] + dy * t
        # sin(t*pi) sorgt dafuer, dass der Versatz an beiden Enden auf 0
        # ausblendet - die Kante trifft die Eckpunkte exakt.
        offset = amplitude * math.sin(t * math.pi * freq + phase) * math.sin(t * math.pi)
        points.append((base_x + nx * offset, base_y + ny * offset))
    points.append(p2)
    return points


def _edge_amplitude(side_a_is_sea, side_b_is_sea, cell_size):
    """Bestimmt, wie stark eine Kante gewellt wird: Kuestenlinien
    (Land/Meer-Grenze oder Kartenrand) deutlich wellig wie eine echte
    Kueste, Grenzen zwischen zwei Landprovinzen nur sanft geschwungen
    (wie gewachsene Verwaltungsgrenzen), Grenzen zwischen zwei
    Meeresfeldern kaum sichtbar, aber nicht perfekt starr."""
    if side_a_is_sea is None or side_b_is_sea is None:
        return 0.24 * cell_size  # Kartenrand - wie eine Kueste behandelt
    if side_a_is_sea != side_b_is_sea:
        return 0.24 * cell_size  # echte Kuestenlinie
    if side_a_is_sea:
        return 0.05 * cell_size  # zwei Meeresfelder
    return 0.08 * cell_size  # zwei Landprovinzen


def generate_world(seed=None, edge_subdivisions=None):
    """Erzeugt die Weltkarte und gibt eine Liste von Provinz-Beschreibungen
    (als dicts) zurueck, sortiert nach ID 0..GRID_COLS*GRID_ROWS-1.
    'edge_subdivisions' steuert ueber die Grafikoptionen, wie glatt die
    Kuesten-/Grenzlinien gezeichnet werden (None = Standardwert)."""
    rng = random.Random(seed)
    n_sub = EDGE_SUBDIVISIONS if edge_subdivisions is None else edge_subdivisions

    total_cells = GRID_COLS * GRID_ROWS
    assert total_cells == LAND_PROVINCES + SEA_PROVINCES, \
        "Rasterabmessungen passen nicht zur gewuenschten Land-/Meeranzahl."

    cell_w = WORLD_W / GRID_COLS
    cell_h = WORLD_H / GRID_ROWS

    # Eckpunkte-Raster (GRID_COLS+1 x GRID_ROWS+1): benachbarte Provinzen
    # teilen sich exakt dieselben Eckpunkte, dadurch entstehen echte,
    # lueckenlos aneinanderstossende Provinzflaechen (wie auf einer
    # richtigen Landkarte) statt blosser Punkte. Die aeusseren Raender
    # bleiben unverzerrt, damit die Welt eine gerade Aussenkante hat.
    corners = {}
    for r in range(GRID_ROWS + 1):
        for c in range(GRID_COLS + 1):
            x = c * cell_w
            y = r * cell_h
            if 0 < r < GRID_ROWS and 0 < c < GRID_COLS:
                x += rng.uniform(-0.28, 0.28) * cell_w
                y += rng.uniform(-0.28, 0.28) * cell_h
            corners[(r, c)] = (x, y)

    land_noise = _make_noise_field(rng, n_components=6, scale=1.0)
    moisture_noise = _make_noise_field(rng, n_components=5, scale=1.4)

    # Ein paar "Kontinentzentren" mit Einflussradius sorgen fuer
    # zusammenhaengende Landmassen statt zufaellig verstreuter Inseln.
    num_continents = rng.randint(4, 6)
    continents = []
    for _ in range(num_continents):
        ccx = rng.uniform(0.1, 0.9) * WORLD_W
        ccy = rng.uniform(0.12, 0.88) * WORLD_H
        radius = rng.uniform(0.16, 0.28) * max(WORLD_W, WORLD_H)
        strength = rng.uniform(1.2, 2.0)
        continents.append((ccx, ccy, radius, strength))

    cell_size = min(WORLD_W / GRID_COLS, WORLD_H / GRID_ROWS)

    cells = []
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            idx = row * GRID_COLS + col
            corner_quad = [
                corners[(row, col)], corners[(row, col + 1)],
                corners[(row + 1, col + 1)], corners[(row + 1, col)],
            ]
            pos = (
                sum(p[0] for p in corner_quad) / 4.0,
                sum(p[1] for p in corner_quad) / 4.0,
            )

            equator_row = (GRID_ROWS - 1) / 2
            dist_from_equator = abs(row - equator_row) / equator_row  # 0..1

            land_score = land_noise(pos[0], pos[1])
            for ccx, ccy, radius, strength in continents:
                dist = ((pos[0] - ccx) ** 2 + (pos[1] - ccy) ** 2) ** 0.5
                land_score += max(0.0, 1.0 - dist / radius) * strength

            moist_raw = moisture_noise(pos[0], pos[1])

            cells.append({
                "id": idx, "row": row, "col": col, "pos": pos,
                "land_score": land_score, "moist_raw": moist_raw,
                "dist_from_equator": dist_from_equator,
            })

    # Exakt LAND_PROVINCES Felder mit dem hoechsten Landwert werden Land,
    # der Rest bleibt Meer - so stimmt die Anzahl immer exakt.
    ranked = sorted(cells, key=lambda c: c["land_score"], reverse=True)
    land_ids = {c["id"] for c in ranked[:LAND_PROVINCES]}

    def cell_is_sea(row, col):
        if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
            return (row * GRID_COLS + col) not in land_ids
        return None  # ausserhalb der Welt (Kartenrand)

    # Gewellte Kanten statt gerader Linien: fuer jede horizontale und
    # vertikale Rasterkante genau EINMAL berechnet, damit sich die
    # beiden angrenzenden Provinzen exakt dieselben Punkte teilen
    # (lueckenloses Kacheln bleibt erhalten) und Kuesten sichtbar
    # natuerlicher wirken als Verwaltungsgrenzen im Landesinneren.
    h_edges = {}  # (row, col) -> Punkte von corners[row,col] nach corners[row,col+1]
    for row in range(GRID_ROWS + 1):
        for col in range(GRID_COLS):
            amp = _edge_amplitude(cell_is_sea(row - 1, col), cell_is_sea(row, col), cell_size)
            h_edges[(row, col)] = _wavy_edge(corners[(row, col)], corners[(row, col + 1)], rng, amp, n_sub)

    v_edges = {}  # (row, col) -> Punkte von corners[row,col] nach corners[row+1,col]
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS + 1):
            amp = _edge_amplitude(cell_is_sea(row, col - 1), cell_is_sea(row, col), cell_size)
            v_edges[(row, col)] = _wavy_edge(corners[(row, col)], corners[(row + 1, col)], rng, amp, n_sub)

    def build_polygon_and_edges(row, col):
        top = h_edges[(row, col)]
        right = v_edges[(row, col + 1)]
        bottom_rev = list(reversed(h_edges[(row + 1, col)]))
        left_rev = list(reversed(v_edges[(row, col)]))

        # Fuellpolygon: einmal rundherum, ohne doppelte Eckpunkte.
        poly = top + right[1:] + bottom_rev[1:] + left_rev[1:]
        if poly[-1] == poly[0]:
            poly = poly[:-1]

        # Einzelne Kanten (fuer Grenzlinien); die Richtung ist fuers
        # Zeichnen egal, Hauptsache es sind exakt dieselben Punkte wie
        # beim jeweiligen Nachbarn.
        idx = row * GRID_COLS + col
        top_n = (idx - GRID_COLS) if row > 0 else None
        bottom_n = (idx + GRID_COLS) if row < GRID_ROWS - 1 else None
        left_n = (idx - 1) if col > 0 else None
        right_n = (idx + 1) if col < GRID_COLS - 1 else None
        edges = [
            (top_n, top), (right_n, right),
            (bottom_n, h_edges[(row + 1, col)]), (left_n, v_edges[(row, col)]),
        ]
        return poly, edges

    moist_values = [c["moist_raw"] for c in cells]
    m_min, m_max = min(moist_values), max(moist_values)

    def normalize_moisture(raw):
        if m_max == m_min:
            return 0.5
        return (raw - m_min) / (m_max - m_min)

    provinces = []
    for c in cells:
        is_sea = c["id"] not in land_ids
        polygon, edges = build_polygon_and_edges(c["row"], c["col"])
        entry = {
            "id": c["id"], "pos": c["pos"], "polygon": polygon, "edges": edges,
            "row": c["row"], "col": c["col"],
            "is_sea": is_sea, "neighbors": [],
        }
        if not is_sea:
            moisture = normalize_moisture(c["moist_raw"])
            climate = _climate_for(c["dist_from_equator"], moisture)
            area = rng.uniform(0.6, 1.6)
            climate_def = CLIMATES[climate]
            village_count = round(climate_def["village_base"] * area)
            village_count = max(1, min(3, village_count))

            city_name = _generate_name(rng, CITY_START, CITY_END)
            village_names = [
                _generate_name(rng, CITY_START, VILLAGE_END)
                for _ in range(village_count)
            ]

            # Ein paar kleine, feste Versatzpunkte fuers Zeichnen von
            # Gelaende-Symbolen (Baeume, Duenen, Grasbueschel, ...) je
            # nach Klima - sorgt fuer eine natuerlichere, detailreichere
            # Kartenoptik statt reiner Flaechenfarbe. Einmal erzeugt und
            # gespeichert, damit sie bei jedem Frame gleich bleiben.
            deco_count = rng.randint(2, 4)
            decorations = [
                (rng.uniform(-0.3, 0.3) * cell_size, rng.uniform(-0.3, 0.3) * cell_size)
                for _ in range(deco_count)
            ]

            # Positionen fuer die Dorf-Symbole: radial um die Stadt
            # (Provinzmitte) verteilt, damit sich Stadt- und Dorf-Icons
            # auf der Karte nicht gegenseitig verdecken.
            village_offsets = []
            base_angle = rng.uniform(0, 2 * math.pi)
            for i in range(village_count):
                angle = base_angle + (2 * math.pi * i / village_count) + rng.uniform(-0.25, 0.25)
                radius = rng.uniform(0.30, 0.42) * cell_size
                village_offsets.append((math.cos(angle) * radius, math.sin(angle) * radius))

            entry.update({
                "climate": climate,
                "area": area,
                "city_name": city_name,
                "village_names": village_names,
                "village_offsets": village_offsets,
                "decorations": decorations,
            })
        else:
            entry["decorations"] = [
                (rng.uniform(-0.3, 0.3) * cell_size, rng.uniform(-0.3, 0.3) * cell_size)
                for _ in range(rng.randint(0, 2))
            ]
        provinces.append(entry)

    # Nachbarschaft ueber das zugrunde liegende Raster (4er-Nachbarschaft:
    # oben/unten/links/rechts). Das reicht fuer Bewegung/Angrenzung aus
    # und bleibt immer planar und eindeutig.
    by_rc = {(p["row"], p["col"]): p for p in provinces}
    for p in provinces:
        r, c = p["row"], p["col"]
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            neighbor = by_rc.get((r + dr, c + dc))
            if neighbor is not None:
                p["neighbors"].append(neighbor["id"])

    provinces.sort(key=lambda p: p["id"])
    return provinces
