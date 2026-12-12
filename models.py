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


class City:
    """Die Stadt einer Provinz: Bevoelkerung + gebaute Gebaeude (Anno-Prinzip)."""

    def __init__(self, name):
        self.name = name
        self.population = 1000
        self.buildings = []  # Liste von Gebaeude-IDs

    def gold_income(self, building_defs):
        base = 5
        for b_id in self.buildings:
            base += building_defs[b_id].gold_bonus
        return base

    def food_income(self, building_defs):
        base = 5
        for b_id in self.buildings:
            base += building_defs[b_id].food_bonus
        return base

    def research_income(self, building_defs):
        base = 2
        for b_id in self.buildings:
            base += building_defs[b_id].research_bonus
        return base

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
    def __init__(self, province_id, name, pos, neighbors):
        self.id = province_id
        self.name = name
        self.pos = pos
        self.neighbors = neighbors
        self.owner_id = None
        self.city = City(name)
        self.army = None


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
