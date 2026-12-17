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


class Settlement:
    """Gemeinsame Basis fuer Stadt und Dorf: eine bebaubare Sechseck-
    Karte aus 'grid_size' Feldern (Stadt: 46, Dorf: 23). Jedes Feld ist
    entweder leer (None) oder traegt eine Gebaeude-ID. 'buildings' wird
    aus dem Raster abgeleitet, damit es immer nur eine Quelle der
    Wahrheit gibt (kein separat gepflegter zweiter Zustand)."""

    def __init__(self, name, climate_def, grid_size):
        self.name = name
        self.climate_def = climate_def
        self.grid_size = grid_size
        self.grid = [None] * grid_size

    @property
    def buildings(self):
        return [b for b in self.grid if b]

    def first_empty_tile(self):
        try:
            return self.grid.index(None)
        except ValueError:
            return None

    def place_building(self, tile_index, building_id):
        self.grid[tile_index] = building_id

    def _building_bonus(self, building_defs, attr):
        return sum(getattr(building_defs[b], attr) for b in self.buildings)


class Village(Settlement):
    """Ein Dorf im Umland einer Stadt - kleiner als die Stadt (23 statt
    46 Baufelder), aber mit demselben Gebaeudesystem. 'offset' ist die
    Position relativ zur Provinzmitte, an der das Dorf-Icon auf der
    Karte gezeichnet wird."""

    GRID_SIZE = 23
    BASE_GOLD = 1
    BASE_FOOD = 3

    def __init__(self, name, climate_def, offset=(0, 0)):
        super().__init__(name, climate_def, Village.GRID_SIZE)
        self.offset = offset

    def gold_income(self, building_defs):
        base = self.BASE_GOLD + self._building_bonus(building_defs, "gold_bonus")
        return round(base * self.climate_def["gold_mod"])

    def food_income(self, building_defs):
        base = self.BASE_FOOD + self._building_bonus(building_defs, "food_bonus")
        return round(base * self.climate_def["food_mod"])

    def research_income(self, building_defs):
        return self._building_bonus(building_defs, "research_bonus")


class City(Settlement):
    """Die Stadt einer Provinz: Bevoelkerung, Klima/Groesse, Doerfer im
    Umland und eine eigene bebaubare Sechseck-Karte mit 46 Feldern."""

    GRID_SIZE = 46

    def __init__(self, name, climate, climate_def, area, villages=None):
        super().__init__(name, climate_def, City.GRID_SIZE)
        self.population = 1000
        self.climate = climate
        self.area = area  # relative Groesse der Provinz, 0.6 - 1.6
        self.villages = villages or []

    def _area_scale(self):
        return 0.8 + 0.4 * self.area

    def gold_income(self, building_defs):
        base = 5 + self._building_bonus(building_defs, "gold_bonus")
        total = round(base * self.climate_def["gold_mod"] * self._area_scale())
        total += sum(v.gold_income(building_defs) for v in self.villages)
        return total

    def food_income(self, building_defs):
        base = 5 + self._building_bonus(building_defs, "food_bonus")
        total = round(base * self.climate_def["food_mod"] * self._area_scale())
        total += sum(v.food_income(building_defs) for v in self.villages)
        return total

    def research_income(self, building_defs):
        base = 2 + self._building_bonus(building_defs, "research_bonus")
        total = round(base * self._area_scale())
        total += sum(v.research_income(building_defs) for v in self.villages)
        return total

    def defense(self, building_defs):
        return 5 + self._building_bonus(building_defs, "defense_bonus")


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
