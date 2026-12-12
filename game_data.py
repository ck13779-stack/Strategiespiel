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

# Vereinfachte Kampagnenkarte (Total-War-Prinzip): Provinzen mit fester
# Position fuers Zeichnen und einer Liste benachbarter Provinzen, in die
# Armeen ziehen koennen.
PROVINCE_DATA = [
    {"id": 0, "name": "Flandern", "pos": (140, 90), "neighbors": [1, 2]},
    {"id": 1, "name": "Burgund", "pos": (280, 110), "neighbors": [0, 2, 3]},
    {"id": 2, "name": "Lothringen", "pos": (190, 230), "neighbors": [0, 1, 4]},
    {"id": 3, "name": "Schwaben", "pos": (400, 160), "neighbors": [1, 4, 5]},
    {"id": 4, "name": "Bayern", "pos": (320, 280), "neighbors": [2, 3, 5, 6]},
    {"id": 5, "name": "Boehmen", "pos": (470, 280), "neighbors": [3, 4, 6]},
    {"id": 6, "name": "Oesterreich", "pos": (390, 400), "neighbors": [4, 5, 7]},
    {"id": 7, "name": "Kaernten", "pos": (310, 440), "neighbors": [4, 6]},
]
