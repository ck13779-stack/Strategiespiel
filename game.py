# -*- coding: utf-8 -*-
"""
Die zentrale Spiellogik: Kampagnenkarte, Rundenablauf, Wirtschaft,
Forschung, Gebaeudebau, Armeebewegung und einfache Kaempfe.
Bewusst ohne Pygame-Abhaengigkeit -> laesst sich unabhaengig von der
grafischen Oberflaeche testen (siehe test_game.py).
"""
import random

from game_data import PROVINCE_DATA, TECH_TREE, BUILDINGS, ERAS
from models import Province, Player, Army, Building


class GameState:
    def __init__(self, seed=None):
        if seed is not None:
            random.seed(seed)

        self.building_defs = {bid: Building(bid, data) for bid, data in BUILDINGS.items()}
        self.tech_defs = TECH_TREE
        self.eras = ERAS

        self.provinces = {}
        for pdata in PROVINCE_DATA:
            prov = Province(pdata["id"], pdata["name"], pdata["pos"], pdata["neighbors"])
            self.provinces[prov.id] = prov

        self.players = [
            Player(0, "Spieler", True, (60, 120, 220)),
            Player(1, "KI-Reich", False, (200, 60, 60)),
        ]

        # Startbesitz: Spieler im Westen, KI im Suedosten, Mitte neutral.
        for pid in (0, 1, 2):
            self.provinces[pid].owner_id = 0
        for pid in (5, 6, 7):
            self.provinces[pid].owner_id = 1

        self.provinces[0].army = Army(0, 10, 0)
        self.provinces[6].army = Army(1, 10, 6)

        self.turn_number = 1
        self.current_player_index = 0
        self.log = []
        self.game_over = None  # None oder Spieler-ID des Siegers

        self.add_log("Runde 1 - {} ist am Zug.".format(self.current_player().name))

    # ---------- Hilfen ----------
    def current_player(self):
        return self.players[self.current_player_index]

    def player_provinces(self, player_id):
        return [p for p in self.provinces.values() if p.owner_id == player_id]

    def add_log(self, text):
        self.log.append(text)
        self.log = self.log[-6:]

    # ---------- Wirtschaft & Forschung ----------
    def collect_income(self, player):
        gold = food = research = 0
        for prov in self.player_provinces(player.id):
            gold += prov.city.gold_income(self.building_defs)
            food += prov.city.food_income(self.building_defs)
            research += prov.city.research_income(self.building_defs)
        player.gold += gold
        player.food += food
        player.research_points += research
        self.advance_research(player)
        return gold, food, research

    def advance_research(self, player):
        if player.current_research is None:
            return
        tech = self.tech_defs[player.current_research]
        if player.research_points >= tech["cost"]:
            player.research_points -= tech["cost"]
            player.researched.add(player.current_research)
            self.add_log("{} erforscht {}.".format(player.name, tech["name"]))
            player.current_research = None

    def start_research(self, player, tech_id):
        if player.current_research is not None:
            return False, "Es wird bereits an einer Technologie geforscht."
        if not player.can_research(tech_id, self.tech_defs):
            return False, "Voraussetzungen fuer diese Technologie fehlen."
        player.current_research = tech_id
        self.add_log("{} beginnt mit der Erforschung von {}.".format(
            player.name, self.tech_defs[tech_id]["name"]))
        return True, "Forschung gestartet."

    def available_techs(self, player):
        return [tid for tid in self.tech_defs if player.can_research(tid, self.tech_defs)]

    # ---------- Gebaeude ----------
    def buildable_in(self, player, province):
        result = []
        for bid in self.building_defs:
            if bid not in province.city.buildings and player.has_building_unlocked(bid, self.tech_defs):
                result.append(bid)
        return result

    def build_building(self, player, province, building_id):
        if province.owner_id != player.id:
            return False, "Das ist nicht deine Provinz."
        if building_id in province.city.buildings:
            return False, "Dieses Gebaeude existiert hier bereits."
        if not player.has_building_unlocked(building_id, self.tech_defs):
            return False, "Die noetige Technologie fehlt noch."
        cost = self.building_defs[building_id].cost
        if player.gold < cost:
            return False, "Nicht genug Gold."
        player.gold -= cost
        province.city.buildings.append(building_id)
        self.add_log("{} baut {} in {}.".format(
            player.name, self.building_defs[building_id].name, province.name))
        return True, "Gebaut."

    # ---------- Armeen & Kampf ----------
    def move_army(self, player, army, target_province_id):
        if army.owner_id != player.id:
            return False, "Das ist nicht deine Armee."
        if army.moves_left <= 0:
            return False, "Diese Armee hat diese Runde schon gezogen."
        origin = self.provinces[army.province_id]
        if target_province_id not in origin.neighbors:
            return False, "Zielprovinz ist nicht benachbart."
        target = self.provinces[target_province_id]

        if target.army is not None and target.army.owner_id != player.id:
            return self._resolve_battle(army, origin, target)

        origin.army = None
        target.army = army
        army.province_id = target_province_id
        army.moves_left -= 1

        if target.owner_id != player.id:
            self.add_log("{} erobert {} kampflos.".format(player.name, target.name))
            target.owner_id = player.id

        self._check_victory()
        return True, "Armee bewegt."

    def _resolve_battle(self, attacker, origin, target_province):
        defender = target_province.army
        defense_bonus = target_province.city.defense(self.building_defs)
        attacker_name = self.players[attacker.owner_id].name
        defender_name = self.players[defender.owner_id].name

        atk_roll = attacker.strength + random.randint(0, 5)
        def_roll = defender.strength + defense_bonus // 2 + random.randint(0, 5)

        attacker.moves_left -= 1

        if atk_roll > def_roll:
            losses = max(1, defender.strength // 2)
            attacker.strength = max(1, attacker.strength - losses // 2)
            origin.army = None
            target_province.army = attacker
            target_province.owner_id = attacker.owner_id
            attacker.province_id = target_province.id
            self.add_log("{} schlaegt {} und erobert {}.".format(
                attacker_name, defender_name, target_province.name))
            self._check_victory()
            return True, "Sieg in der Schlacht."
        else:
            losses = max(1, attacker.strength // 2)
            attacker.strength = max(1, attacker.strength - losses)
            self.add_log("{} wird bei {} zurueckgeschlagen.".format(
                attacker_name, target_province.name))
            return True, "Niederlage in der Schlacht."

    def _check_victory(self):
        for player in self.players:
            others_have_land = any(
                p.owner_id == other.id
                for p in self.provinces.values()
                for other in self.players if other.id != player.id
            )
        owners = {p.owner_id for p in self.provinces.values() if p.owner_id is not None}
        if len(owners) == 1:
            self.game_over = owners.pop()
            self.add_log("{} hat alle Provinzen erobert und gewinnt!".format(
                self.players[self.game_over].name))

    # ---------- Runden ----------
    def end_turn(self):
        if self.game_over is not None:
            return

        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        if self.current_player_index == 0:
            self.turn_number += 1

        next_player = self.current_player()
        self.collect_income(next_player)
        for prov in self.player_provinces(next_player.id):
            if prov.army:
                prov.army.reset_moves()

        self.add_log("Runde {} - {} ist am Zug.".format(self.turn_number, next_player.name))

        if not next_player.is_human and self.game_over is None:
            self.run_ai_turn(next_player)

    def run_ai_turn(self, player):
        """Sehr einfache KI: zufaellig forschen, bauen und angreifen."""
        if player.current_research is None:
            options = self.available_techs(player)
            if options:
                self.start_research(player, random.choice(options))

        for prov in self.player_provinces(player.id):
            buildable = self.buildable_in(player, prov)
            if buildable:
                bid = random.choice(buildable)
                if player.gold >= self.building_defs[bid].cost:
                    self.build_building(player, prov, bid)

        for prov in list(self.player_provinces(player.id)):
            army = prov.army
            if army and army.moves_left > 0:
                neighbor_ids = prov.neighbors
                enemy_targets = [
                    nid for nid in neighbor_ids
                    if self.provinces[nid].owner_id is not None and self.provinces[nid].owner_id != player.id
                ]
                if enemy_targets and random.random() < 0.6:
                    self.move_army(player, army, random.choice(enemy_targets))
