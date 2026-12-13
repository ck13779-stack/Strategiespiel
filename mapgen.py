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
import random

from game_data import (
    GRID_COLS, GRID_ROWS, WORLD_W, WORLD_H, LAND_PROVINCES, SEA_PROVINCES,
    CLIMATES,
)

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


def generate_world(seed=None):
    """Erzeugt die Weltkarte und gibt eine Liste von Provinz-Beschreibungen
    (als dicts) zurueck, sortiert nach ID 0..GRID_COLS*GRID_ROWS-1."""
    rng = random.Random(seed)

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

    cells = []
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            idx = row * GRID_COLS + col
            polygon = [
                corners[(row, col)], corners[(row, col + 1)],
                corners[(row + 1, col + 1)], corners[(row + 1, col)],
            ]
            pos = (
                sum(p[0] for p in polygon) / 4.0,
                sum(p[1] for p in polygon) / 4.0,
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
                "polygon": polygon,
                "land_score": land_score, "moist_raw": moist_raw,
                "dist_from_equator": dist_from_equator,
            })

    # Exakt LAND_PROVINCES Felder mit dem hoechsten Landwert werden Land,
    # der Rest bleibt Meer - so stimmt die Anzahl immer exakt.
    ranked = sorted(cells, key=lambda c: c["land_score"], reverse=True)
    land_ids = {c["id"] for c in ranked[:LAND_PROVINCES]}

    moist_values = [c["moist_raw"] for c in cells]
    m_min, m_max = min(moist_values), max(moist_values)

    def normalize_moisture(raw):
        if m_max == m_min:
            return 0.5
        return (raw - m_min) / (m_max - m_min)

    provinces = []
    for c in cells:
        is_sea = c["id"] not in land_ids
        entry = {
            "id": c["id"], "pos": c["pos"], "polygon": c["polygon"],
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

            entry.update({
                "climate": climate,
                "area": area,
                "city_name": city_name,
                "village_names": village_names,
            })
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
