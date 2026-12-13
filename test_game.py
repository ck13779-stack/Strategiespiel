# -*- coding: utf-8 -*-
"""Automatisierte Tests fuer die Spiellogik und die Weltgenerierung,
ohne Pygame. Arbeitet bewusst nicht mit festen Provinz-IDs, da die
Karte prozedural erzeugt wird - stattdessen werden Provinzen jeweils
ueber die Spiel-API gesucht (Besitz, Nachbarschaft, Land/Meer)."""
from game import GameState
from game_data import GRID_COLS, GRID_ROWS, LAND_PROVINCES, SEA_PROVINCES
import mapgen


def test_world_has_correct_counts():
    world = mapgen.generate_world(seed=1)
    assert len(world) == GRID_COLS * GRID_ROWS == 300
    land = [p for p in world if not p["is_sea"]]
    sea = [p for p in world if p["is_sea"]]
    assert len(land) == LAND_PROVINCES == 200
    assert len(sea) == SEA_PROVINCES == 100
    print("OK: Weltkarte hat genau 200 Land- und 100 Meeresfelder")


def test_world_is_deterministic_for_same_seed():
    world_a = mapgen.generate_world(seed=42)
    world_b = mapgen.generate_world(seed=42)
    for a, b in zip(world_a, world_b):
        assert a["is_sea"] == b["is_sea"]
        if not a["is_sea"]:
            assert a["climate"] == b["climate"]
            assert a["city_name"] == b["city_name"]
            assert a["village_names"] == b["village_names"]
    print("OK: Gleicher Seed erzeugt reproduzierbar dieselbe Welt")


def test_every_land_province_has_city_and_1_to_3_villages():
    world = mapgen.generate_world(seed=7)
    for p in world:
        if p["is_sea"]:
            continue
        assert p["city_name"]
        assert 1 <= len(p["village_names"]) <= 3
    print("OK: Jede Landprovinz hat eine Stadt und 1-3 Doerfer")


def test_climate_distribution_resembles_earth():
    """Aequatornahe Provinzen sollten eher tropisch/trocken-warm sein,
    polnahe Provinzen eher kalt (taiga/arktisch)."""
    world = mapgen.generate_world(seed=3)
    by_rc = {(p["row"], p["col"]): p for p in world}

    equator_row = (GRID_ROWS - 1) // 2
    equator_climates = {
        by_rc[(equator_row, c)]["climate"]
        for c in range(GRID_COLS)
        if not by_rc[(equator_row, c)]["is_sea"]
    }
    polar_climates = set()
    for row in (0, GRID_ROWS - 1):
        for c in range(GRID_COLS):
            p = by_rc[(row, c)]
            if not p["is_sea"]:
                polar_climates.add(p["climate"])

    warm = {"tropisch", "savanne", "wueste"}
    cold = {"taiga", "arktisch"}
    assert equator_climates <= warm | {"gemaessigt", "steppe"}, equator_climates
    if polar_climates:
        assert polar_climates <= cold | {"taiga"}, polar_climates
    print("OK: Klimaverteilung folgt dem Breitengrad (warm am Aequator, kalt an den Polen)")


def test_polygons_tile_without_gaps():
    """Benachbarte Provinzen muessen sich exakt zwei Eckpunkte teilen,
    damit die Flaechen auf der Karte lueckenlos aneinanderstossen."""
    world = mapgen.generate_world(seed=4)
    by_id = {p["id"]: p for p in world}
    checked = 0
    for p in world:
        for n_id in p["neighbors"]:
            n = by_id[n_id]
            shared = [pt for pt in p["polygon"] if pt in n["polygon"]]
            assert len(shared) == 2, (p["id"], n_id, len(shared))
            checked += 1
    assert checked > 0
    print("OK: Alle Provinzflaechen teilen sich exakt die Eckpunkte mit ihren Nachbarn")


def test_neighbors_are_symmetric_and_grid_based():
    world = mapgen.generate_world(seed=9)
    by_id = {p["id"]: p for p in world}
    for p in world:
        for n_id in p["neighbors"]:
            assert p["id"] in by_id[n_id]["neighbors"], "Nachbarschaft muss gegenseitig sein"
        assert 2 <= len(p["neighbors"]) <= 4  # Rasterfelder haben 2-4 Nachbarn (Ecken/Raender weniger)
    print("OK: Nachbarschaften sind symmetrisch und rasterbasiert (2-4 Nachbarn)")


def test_game_state_builds_on_generated_world():
    gs = GameState(seed=1, map_seed=1)
    assert len(gs.provinces) == 300
    land_count = sum(1 for p in gs.provinces.values() if not p.is_sea)
    assert land_count == 200

    player_land = gs.player_provinces(0)
    ai_land = gs.player_provinces(1)
    assert len(player_land) >= 1
    assert len(ai_land) >= 1
    assert all(not p.is_sea for p in player_land)
    assert all(not p.is_sea for p in ai_land)

    player_capital = next(p for p in player_land if p.army is not None)
    assert player_capital.army.owner_id == 0
    print("OK: Spielzustand wird korrekt aus der generierten Welt aufgebaut (Hauptstaedte, Armeen)")


def test_income_and_research():
    gs = GameState(seed=1, map_seed=1)
    player = gs.current_player()
    gold_before = player.gold
    gold, food, research = gs.collect_income(player)
    assert player.gold == gold_before + gold
    assert gold > 0 and food > 0 and research > 0

    ok, msg = gs.start_research(player, "landwirtschaft")
    assert ok, msg
    ok2, msg2 = gs.start_research(player, "bankwesen")
    assert not ok2  # Voraussetzung fehlt
    print("OK: Einkommen (inkl. Klimazone/Doerfer) und Forschungsregeln korrekt")


def test_research_completes_and_unlocks_building():
    gs = GameState(seed=1, map_seed=1)
    player = gs.current_player()
    prov = gs.player_provinces(player.id)[0]

    gs.start_research(player, "landwirtschaft")
    player.research_points = 1000
    gs.advance_research(player)
    assert "landwirtschaft" in player.researched
    assert player.has_building_unlocked("kornspeicher", gs.tech_defs)

    player.gold = 1000
    ok, msg = gs.build_building(player, prov, "kornspeicher")
    assert ok, msg
    assert "kornspeicher" in prov.city.buildings
    print("OK: Forschung schaltet Gebaeude frei, Bau funktioniert")


def test_movement_blocks_sea_and_allows_land():
    gs = GameState(seed=2, map_seed=2)
    player = gs.current_player()
    capital = next(p for p in gs.player_provinces(player.id) if p.army is not None)
    army = capital.army

    sea_neighbor = next((n for n in capital.neighbors if gs.provinces[n].is_sea), None)
    if sea_neighbor is not None:
        ok, msg = gs.move_army(player, army, sea_neighbor)
        assert not ok, "Bewegung auf ein Meeresfeld sollte ohne Flotte abgelehnt werden"
        assert army.moves_left == 1  # fehlgeschlagene Bewegung verbraucht keinen Zug

    land_neighbor = next(
        (n for n in capital.neighbors if not gs.provinces[n].is_sea and n != capital.id),
        None,
    )
    assert land_neighbor is not None, "Hauptstadt sollte mindestens einen Land-Nachbarn haben"
    ok, msg = gs.move_army(player, army, land_neighbor)
    assert ok, msg
    assert army.moves_left == 0
    print("OK: Bewegung auf Meeresfelder wird blockiert, auf Landfelder funktioniert sie")


def test_full_turn_cycle_and_ai():
    gs = GameState(seed=3, map_seed=3)
    assert gs.current_player().id == 0
    gs.end_turn()  # Spieler -> KI, KI-Zug laeuft automatisch
    gs.end_turn()
    assert gs.turn_number >= 1
    print("OK: Rundenwechsel inkl. KI-Zug laeuft ohne Fehler durch (grosse Karte)")


def test_year_calculation():
    gs = GameState(seed=5, map_seed=5)
    assert gs.current_year() == 1300
    gs.turn_number = 3
    assert gs.current_year() == 1301
    gs.turn_number = gs.max_turns
    assert gs.current_year() == 1799
    print("OK: Jahr wird korrekt aus der Rundennummer berechnet (1300-1799)")


def test_turn_limit_ends_game():
    gs = GameState(seed=6, map_seed=6)
    gs.turn_number = gs.max_turns
    gs._check_turn_limit()
    assert gs.game_over is not None
    assert gs.game_over_reason == "rundenlimit"
    print("OK: Spiel endet automatisch bei Erreichen des Rundenlimits")


if __name__ == "__main__":
    test_world_has_correct_counts()
    test_world_is_deterministic_for_same_seed()
    test_every_land_province_has_city_and_1_to_3_villages()
    test_climate_distribution_resembles_earth()
    test_polygons_tile_without_gaps()
    test_neighbors_are_symmetric_and_grid_based()
    test_game_state_builds_on_generated_world()
    test_income_and_research()
    test_research_completes_and_unlocks_building()
    test_movement_blocks_sea_and_allows_land()
    test_full_turn_cycle_and_ai()
    test_year_calculation()
    test_turn_limit_ends_game()
    print("\nAlle Tests erfolgreich.")
