# -*- coding: utf-8 -*-
"""
Statische Spieldaten: Zeitalter, Technologiebaum, Gebaeude, Provinzen.
Das ist bewusst von der Spiellogik (game.py) getrennt, damit du hier
leicht neue Technologien, Gebaeude oder Provinzen ergaenzen kannst,
ohne den Rest des Codes anzufassen.
"""

ERAS = [
    "Spaetmittelalter (ab 1300)",
    "Renaissance (ab 1500)",
    "Fruehe Neuzeit (ab 1700)",
]

# Zeitrahmen der Kampagne: Start- und Endjahr sowie die maximale Anzahl
# an Spielrunden. Zwei Runden entsprechen einem Jahr, d. h. bei 1000
# Runden deckt die Kampagne 500 Jahre ab (1300 bis 1799).
START_YEAR = 1300
MAX_TURNS = 1000
TURNS_PER_YEAR = 2

# Technologiebaum im Stil von Civilization: jede Technologie gehoert zu
# einem Zeitalter, kostet Forschungspunkte, braucht Voraussetzungen und
# schaltet meist ein Gebaeude frei.
TECH_TREE = {
    "landwirtschaft": {
        "name": "Fruchtfolge", "era": 0, "cost": 40,
        "prereqs": [], "unlocks_building": "kornspeicher",
    },
    "handwerk": {
        "name": "Zunftwesen", "era": 0, "cost": 40,
        "prereqs": [], "unlocks_building": "werkstatt",
    },
    "befestigung": {
        "name": "Steinmauern", "era": 0, "cost": 60,
        "prereqs": [], "unlocks_building": "stadtmauer",
    },
    "bankwesen": {
        "name": "Bankwesen", "era": 1, "cost": 80,
        "prereqs": ["landwirtschaft"], "unlocks_building": "bank",
    },
    "schwarzpulver": {
        "name": "Schwarzpulver", "era": 1, "cost": 90,
        "prereqs": ["handwerk"], "unlocks_building": None,
    },
    "navigation": {
        "name": "Navigation", "era": 1, "cost": 100,
        "prereqs": ["handwerk"], "unlocks_building": "hafen",
    },
    "manufaktur": {
        "name": "Manufakturwesen", "era": 2, "cost": 140,
        "prereqs": ["bankwesen", "schwarzpulver"], "unlocks_building": "manufaktur",
    },
    "aufklaerung": {
        "name": "Aufklaerung", "era": 2, "cost": 160,
        "prereqs": ["navigation"], "unlocks_building": "universitaet",
    },
}

# Gebaeude, die ueber den Techtree freigeschaltet werden (Anno-Prinzip:
# jedes Gebaeude liefert einen Bonus auf die Stadtproduktion).
BUILDINGS = {
    "kornspeicher": {"name": "Kornspeicher", "cost": 50, "food_bonus": 5},
    "werkstatt": {"name": "Werkstatt", "cost": 60, "gold_bonus": 3},
    "stadtmauer": {"name": "Stadtmauer", "cost": 70, "defense_bonus": 5},
    "bank": {"name": "Bank", "cost": 90, "gold_bonus": 6},
    "hafen": {"name": "Hafen", "cost": 90, "gold_bonus": 5},
    "manufaktur": {"name": "Manufaktur", "cost": 130, "gold_bonus": 10},
    "universitaet": {"name": "Universitaet", "cost": 140, "research_bonus": 5},
}

# Prozedurale Weltkarte (siehe mapgen.py): ein Raster aus GRID_COLS x
# GRID_ROWS Feldern, davon LAND_PROVINCES Land und SEA_PROVINCES Meer.
# 25 x 12 = 300 Felder, Seitenverhaeltnis 2,08:1 wie eine vereinfachte
# Weltkarte (aehnlich einer Plattkarte/Mercator-Projektion).
GRID_COLS = 25
GRID_ROWS = 12
LAND_PROVINCES = 200
SEA_PROVINCES = 100

# Groesse der "Welt" in abstrakten Karteneinheiten (wird beim Zeichnen
# skaliert/verschoben, siehe main.py).
WORLD_W = 1000
WORLD_H = 480

# Klimazonen von Aequator zu Pol, angelehnt an die Erde: Regenwald am
# Aequator, Wueste/Savanne in den Subtropen (~30 Grad), gemaessigte
# Zone/Steppe in mittleren Breiten, Taiga und Tundra/Arktis an den
# Polen. village_base beeinflusst zusammen mit der Provinzgroesse, wie
# viele Doerfer (1-3) eine Provinz erhaelt.
CLIMATES = {
    "tropisch": {
        "name": "Tropisch (Regenwald)", "color": (34, 120, 46),
        "food_mod": 1.3, "gold_mod": 0.9, "village_base": 2.6,
    },
    "savanne": {
        "name": "Savanne", "color": (189, 168, 64),
        "food_mod": 1.1, "gold_mod": 1.0, "village_base": 2.2,
    },
    "wueste": {
        "name": "Wueste", "color": (224, 196, 124),
        "food_mod": 0.4, "gold_mod": 0.8, "village_base": 1.1,
    },
    "gemaessigt": {
        "name": "Gemaessigt (Wald/Ackerland)", "color": (72, 148, 70),
        "food_mod": 1.2, "gold_mod": 1.1, "village_base": 2.4,
    },
    "steppe": {
        "name": "Steppe", "color": (171, 178, 92),
        "food_mod": 0.8, "gold_mod": 0.9, "village_base": 1.6,
    },
    "taiga": {
        "name": "Taiga", "color": (61, 101, 91),
        "food_mod": 0.7, "gold_mod": 0.9, "village_base": 1.4,
    },
    "arktisch": {
        "name": "Arktisch/Tundra", "color": (212, 221, 226),
        "food_mod": 0.3, "gold_mod": 0.6, "village_base": 1.0,
    },
}
SEA_COLOR = (36, 70, 110)

# Bebaubare Sechseck-Karten von Stadt und Dorf: Feldanzahl je Zeile,
# symmetrisch angeordnet (schmal oben/unten, breit in der Mitte), damit
# der Umriss sechseckig wirkt. Stadt = 46 Felder (6+10+14+10+6), Dorf =
# 23 Felder (3+5+7+5+3) - exakt die Haelfte der Stadt-Feldanzahl.
CITY_HEX_ROWS = [6, 10, 14, 10, 6]
VILLAGE_HEX_ROWS = [3, 5, 7, 5, 3]
assert sum(CITY_HEX_ROWS) == 46
assert sum(VILLAGE_HEX_ROWS) == 23

# Handel beim Kraemer: feste Pakete mit leichtem Aufschlag des Haendlers
# (Verkaufspreis < Kaufpreis), damit die Waage auch einen Zweck hat.
TRADE_SELL_FOOD_AMOUNT = 10
TRADE_SELL_FOOD_GOLD = 4
TRADE_BUY_FOOD_GOLD = 6
TRADE_BUY_FOOD_AMOUNT = 10
