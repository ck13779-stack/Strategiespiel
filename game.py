# -*- coding: utf-8 -*-
"""
Die zentrale Spiellogik: Kampagnenkarte, Rundenablauf, Wirtschaft,
Forschung, Gebaeudebau, Armeebewegung und einfache Kaempfe.
Bewusst ohne Pygame-Abhaengigkeit -> laesst sich unabhaengig von der
grafischen Oberflaeche testen (siehe test_game.py).
"""
import random

import mapgen
from game_data import (
    TECH_TREE, BUILDINGS, ERAS, START_YEAR, MAX_TURNS, TURNS_PER_YEAR,
    CLIMATES, GRID_COLS, GRID_ROWS,
    TRADE_SELL_FOOD_AMOUNT, TRADE_SELL_FOOD_GOLD,
    TRADE_BUY_FOOD_GOLD, TRADE_BUY_FOOD_AMOUNT,
)
from models import Province, Player, Army, Building, City, Village


class GameState:
    def __init__(self, seed=None, map_seed=None, edge_subdivisions=None):
        if seed is not None:
            random.seed(seed)

        self.building_defs = {bid: Building(bid, data) for bid, data in BUILDINGS.items()}
        self.tech_defs = TECH_TREE
        self.eras = ERAS
        self.start_year = START_YEAR
        self.max_turns = MAX_TURNS
        self.turns_per_year = TURNS_PER_YEAR

        self.provinces = {}
        world = mapgen.generate_world(
            seed=map_seed if map_seed is not None else seed,
            edge_subdivisions=edge_subdivisions,
        )
        for pdata in world:
            if pdata["is_sea"]:
                prov = Province(
                    pdata["id"], pdata["pos"], pdata["polygon"],
                    pdata["edges"], pdata["decorations"], pdata["neighbors"],
                    is_sea=True,
                )
            else:
                climate_def = CLIMATES[pdata["climate"]]
                villages = [
                    Village(vname, climate_def, offset)
                    for vname, offset in zip(pdata["village_names"], pdata["village_offsets"])
                ]
                city = City(
                    pdata["city_name"], pdata["climate"], climate_def,
                    pdata["area"], villages,
                )
                prov = Province(
                    pdata["id"], pdata["pos"], pdata["polygon"],
                    pdata["edges"], pdata["decorations"], pdata["neighbors"],
                    is_sea=False, city=city,
                )
            self.provinces[prov.id] = prov

        self.players = [
            Player(0, "Spieler", True, (60, 120, 220)),
            Player(1, "KI-Reich", False, (200, 60, 60)),
        ]

        capital_player, capital_ai = self._pick_start_provinces()
        self._assign_starting_territory(capital_player, 0)
        self._assign_starting_territory(capital_ai, 1)

        self.provinces[capital_player].army = Army(0, 10, capital_player)
        self.provinces[capital_ai].army = Army(1, 10, capital_ai)

    def _pick_start_provinces(self):
        """Waehlt zwei Landprovinzen weit auseinander (Westen fuer den
        Spieler, Osten fuer die KI), moeglichst nahe am Aequator, wo die
        Klimazonen meist fruchtbarer sind."""
        land = [p for p in self.provinces.values() if not p.is_sea]
        # Sortiere nach Spalte (ungefaehr aus der x-Position ableitbar)
        land_sorted = sorted(land, key=lambda p: p.pos[0])
        western_third = land_sorted[: max(1, len(land_sorted) // 3)]
        eastern_third = land_sorted[-max(1, len(land_sorted) // 3):]

        def closest_to_equator(candidates):
            mid_y = self._world_center_y()
            return min(candidates, key=lambda p: abs(p.pos[1] - mid_y))

        capital_player = closest_to_equator(western_third).id
        capital_ai = closest_to_equator(eastern_third).id
        return capital_player, capital_ai

    def _world_center_y(self):
        from game_data import WORLD_H
        return WORLD_H / 2

    def _assign_starting_territory(self, capital_id, player_id):
        """Die Hauptstadt und ihre direkten Land-Nachbarn gehoeren zu
        Beginn dem jeweiligen Reich."""
        self.provinces[capital_id].owner_id = player_id
        for nid in self.provinces[capital_id].neighbors:
            neighbor = self.provinces[nid]
            if not neighbor.is_sea and neighbor.owner_id is None:
                neighbor.owner_id = player_id

        self.turn_number = 1
        self.current_player_index = 0
        self.log = []
        self.game_over = None  # None, Spieler-ID des Siegers, oder "unentschieden"
        self.game_over_reason = None  # "eroberung" oder "rundenlimit"

        self.add_log("Jahr {} (Runde 1/{}) - {} ist am Zug.".format(
            self.current_year(), self.max_turns, self.current_player().name))

    # ---------- Hilfen ----------
    def current_player(self):
        return self.players[self.current_player_index]

    def current_year(self):
        """Jeweils zwei Runden entsprechen einem Jahr."""
        return self.start_year + (self.turn_number - 1) // self.turns_per_year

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

    # ---------- Gebaeude (Sechseck-Baukarte von Stadt/Dorf) ----------
    def buildable_in(self, player, settlement):
        """Welche Gebaeude in dieser Siedlung (Stadt ODER Dorf) noch
        gebaut werden koennten (Technologie vorhanden, noch nicht
        gebaut) - unabhaengig davon, ob gerade ein freies Feld frei ist."""
        result = []
        for bid in self.building_defs:
            if bid not in settlement.buildings and player.has_building_unlocked(bid, self.tech_defs):
                result.append(bid)
        return result

    def build_in_settlement(self, player, province, settlement, building_id, tile_index=None):
        """Baut ein Gebaeude auf einem Feld der Sechseck-Baukarte einer
        Stadt oder eines Dorfes. Ohne 'tile_index' wird automatisch das
        erste freie Feld verwendet (z. B. fuer die KI, der die genaue
        Position egal ist)."""
        if province.owner_id != player.id:
            return False, "Das ist nicht deine Provinz."
        if building_id in settlement.buildings:
            return False, "Dieses Gebaeude existiert hier bereits."
        if not player.has_building_unlocked(building_id, self.tech_defs):
            return False, "Die noetige Technologie fehlt noch."

        if tile_index is None:
            tile_index = settlement.first_empty_tile()
            if tile_index is None:
                return False, "Keine freie Baustelle mehr."
        elif not (0 <= tile_index < settlement.grid_size):
            return False, "Ungueltiges Baufeld."
        elif settlement.grid[tile_index] is not None:
            return False, "Dieses Feld ist bereits bebaut."

        cost = self.building_defs[building_id].cost
        if player.gold < cost:
            return False, "Nicht genug Gold."

        player.gold -= cost
        settlement.place_building(tile_index, building_id)
        self.add_log("{} baut {} in {} ({}).".format(
            player.name, self.building_defs[building_id].name, settlement.name, province.name))
        return True, "Gebaut."

    def build_building(self, player, province, building_id):
        """Kurzform fuer den Bau in der STADT einer Provinz (nutzt
        automatisch das erste freie Feld) - vor allem fuer die KI."""
        return self.build_in_settlement(player, province, province.city, building_id)

    # ---------- Handel beim Kraemer ----------
    def sell_food(self, player):
        if player.food < TRADE_SELL_FOOD_AMOUNT:
            return False, "Nicht genug Nahrung zum Verkaufen."
        player.food -= TRADE_SELL_FOOD_AMOUNT
        player.gold += TRADE_SELL_FOOD_GOLD
        self.add_log("{} verkauft {} Nahrung fuer {} Gold.".format(
            player.name, TRADE_SELL_FOOD_AMOUNT, TRADE_SELL_FOOD_GOLD))
        return True, "Verkauft."

    def buy_food(self, player):
        if player.gold < TRADE_BUY_FOOD_GOLD:
            return False, "Nicht genug Gold zum Kaufen."
        player.gold -= TRADE_BUY_FOOD_GOLD
        player.food += TRADE_BUY_FOOD_AMOUNT
        self.add_log("{} kauft {} Nahrung fuer {} Gold.".format(
            player.name, TRADE_BUY_FOOD_AMOUNT, TRADE_BUY_FOOD_GOLD))
        return True, "Gekauft."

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
        if target.is_sea:
            return False, "Meeresfelder koennen ohne Flotte noch nicht betreten werden."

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
        owners = {p.owner_id for p in self.provinces.values() if p.owner_id is not None}
        if len(owners) == 1:
            self.game_over = owners.pop()
            self.game_over_reason = "eroberung"
            self.add_log("{} hat alle Provinzen erobert und gewinnt!".format(
                self.players[self.game_over].name))

    def _check_turn_limit(self):
        if self.game_over is not None or self.turn_number < self.max_turns:
            return
        # Rundenlimit erreicht: Sieger ist, wer die meisten Provinzen haelt.
        counts = {p.id: 0 for p in self.players}
        for prov in self.provinces.values():
            if prov.owner_id is not None:
                counts[prov.owner_id] += 1

        best_id = max(counts, key=lambda pid: counts[pid])
        tied = [pid for pid, c in counts.items() if c == counts[best_id]]

        self.game_over_reason = "rundenlimit"
        if len(tied) > 1 or counts[best_id] == 0:
            self.game_over = "unentschieden"
            self.add_log("Jahr {} erreicht - unentschieden ({} Provinzen pro Seite).".format(
                self.current_year(), counts[best_id]))
        else:
            self.game_over = best_id
            self.add_log("Jahr {} erreicht - {} haelt die meisten Provinzen und gewinnt!".format(
                self.current_year(), self.players[best_id].name))

    # ---------- Runden ----------
    def end_turn(self):
        """Beendet den Zug des aktuellen Spielers. Ist der naechste
        Spieler eine KI, handelt sie sofort und beendet ihren Zug
        ebenfalls automatisch - das setzt sich fort, bis wieder ein
        menschlicher Spieler am Zug ist oder das Spiel endet. So muss
        man nicht nach jeder KI fuer sie extra klicken, und ganze
        Partien lassen sich auch automatisiert ueber viele Runden
        durchspielen/testen."""
        if self.game_over is not None:
            return

        while True:
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
            if self.current_player_index == 0:
                self.turn_number += 1

            self._check_turn_limit()
            if self.game_over is not None:
                return

            next_player = self.current_player()
            self.collect_income(next_player)
            for prov in self.player_provinces(next_player.id):
                if prov.army:
                    prov.army.reset_moves()

            self.add_log("Jahr {} (Runde {}/{}) - {} ist am Zug.".format(
                self.current_year(), self.turn_number, self.max_turns, next_player.name))

            if next_player.is_human:
                return

            self.run_ai_turn(next_player)
            # Schleife laeuft weiter: die KI beendet ihren eigenen Zug
            # jetzt automatisch mit, statt haengen zu bleiben.

    def run_ai_turn(self, player):
        """Sehr einfache KI: zufaellig forschen, bauen und angreifen."""
        if player.current_research is None:
            options = self.available_techs(player)
            if options:
                self.start_research(player, random.choice(options))

        for prov in self.player_provinces(player.id):
            buildable = self.buildable_in(player, prov.city)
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
                    if not self.provinces[nid].is_sea
                    and self.provinces[nid].owner_id is not None
                    and self.provinces[nid].owner_id != player.id
                ]
                if enemy_targets and random.random() < 0.6:
                    self.move_army(player, army, random.choice(enemy_targets))
