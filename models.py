# -*- coding: utf-8 -*-
"""
Datenklassen fuer Gebaeude, Staedte, Armeen, Provinzen und Spieler.
Enthaelt bewusst keine Pygame-Abhaengigkeit, damit die Spielregeln
unabhaengig von der grafischen Oberflaeche getestet werden koennen.
"""


class Building:
    def __init__(self, building_id, data):
        self.id = building_id
        self.name = data["name"]
        self.cost = data["cost"]
        self.gold_bonus = data.get("gold_bonus", 0)
        self.food_bonus = data.get("food_bonus", 0)
        self.defense_bonus = data.get("defense_bonus", 0)
        self.research_bonus = data.get("research_bonus", 0)


class Village:
    """Ein Dorf im Umland einer Stadt. Liefert einen kleinen, vom Klima
    abhaengigen Grundertrag und hat selbst keine Gebaeude."""

    def __init__(self, name, climate_def):
        self.name = name
        self.food_bonus = round(3 * climate_def["food_mod"])
        self.gold_bonus = round(1 * climate_def["gold_mod"])


class City:
    """Die Stadt einer Provinz: Bevoelkerung, Klima/Groesse, Doerfer im
    Umland und gebaute Gebaeude (Anno-Prinzip)."""

    def __init__(self, name, climate, climate_def, area, villages=None):
        self.name = name
        self.population = 1000
        self.climate = climate
        self.climate_def = climate_def
        self.area = area  # relative Groesse der Provinz, 0.6 - 1.6
        self.villages = villages or []
        self.buildings = []  # Liste von Gebaeude-IDs

    def _area_scale(self):
        return 0.8 + 0.4 * self.area

    def gold_income(self, building_defs):
        base = 5
        for b_id in self.buildings:
            base += building_defs[b_id].gold_bonus
        total = round(base * self.climate_def["gold_mod"] * self._area_scale())
        total += sum(v.gold_bonus for v in self.villages)
        return total

    def food_income(self, building_defs):
        base = 5
        for b_id in self.buildings:
            base += building_defs[b_id].food_bonus
        total = round(base * self.climate_def["food_mod"] * self._area_scale())
        total += sum(v.food_bonus for v in self.villages)
        return total

    def research_income(self, building_defs):
        base = 2
        for b_id in self.buildings:
            base += building_defs[b_id].research_bonus
        return round(base * self._area_scale())

    def defense(self, building_defs):
        base = 5
        for b_id in self.buildings:
            base += building_defs[b_id].defense_bonus
        return base


class Army:
    def __init__(self, owner_id, strength, province_id):
        self.owner_id = owner_id
        self.strength = strength
        self.province_id = province_id
        self.moves_left = 1

    def reset_moves(self):
        self.moves_left = 1


class Province:
    def __init__(self, province_id, pos, polygon, edges, decorations, neighbors, is_sea, city=None):
        self.id = province_id
        self.pos = pos
        self.polygon = polygon  # Liste von (x, y)-Punkten der Provinzflaeche (gewellte Kanten)
        self.edges = edges  # [(nachbar_id_oder_None, [punkte]), ...] fuer Grenzlinien
        self.decorations = decorations  # [(dx, dy), ...] relative Versatzpunkte fuer Gelaende-Symbole
        self.neighbors = neighbors
        self.is_sea = is_sea
        self.owner_id = None
        self.city = city  # None bei Meeresfeldern
        self.army = None

    @property
    def name(self):
        if self.is_sea:
            return "Meeresfeld {}".format(self.id)
        return self.city.name


class Player:
    def __init__(self, player_id, name, is_human, color):
        self.id = player_id
        self.name = name
        self.is_human = is_human
        self.color = color
        self.gold = 100
        self.food = 100
        self.researched = set()
        self.current_research = None
        self.research_points = 0

    def can_research(self, tech_id, tech_defs):
        if tech_id in self.researched or tech_id == self.current_research:
            return False
        tech = tech_defs[tech_id]
        return all(p in self.researched for p in tech["prereqs"])

    def has_building_unlocked(self, building_id, tech_defs):
        for tech_id, tech in tech_defs.items():
            if tech.get("unlocks_building") == building_id and tech_id in self.researched:
                return True
        return False
