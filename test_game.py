# -*- coding: utf-8 -*-
"""Automatisierte Tests fuer die Spiellogik und die Weltgenerierung,
ohne Pygame. Arbeitet bewusst nicht mit festen Provinz-IDs, da die
Karte prozedural erzeugt wird - stattdessen werden Provinzen jeweils
ueber die Spiel-API gesucht (Besitz, Nachbarschaft, Land/Meer)."""
from game import GameState
from game_data import GRID_COLS, GRID_ROWS, LAND_PROVINCES, SEA_PROVINCES
import mapgen
from mapgen import EDGE_SUBDIVISIONS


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
    """Benachbarte Provinzen muessen sich die komplette (gewellte)
    gemeinsame Kante teilen, damit die Flaechen auf der Karte
    luecken- und versatzlos aneinanderstossen - jede Kante hat
    EDGE_SUBDIVISIONS Zwischenpunkte plus die beiden Endpunkte."""
    world = mapgen.generate_world(seed=4)
    by_id = {p["id"]: p for p in world}
    expected_len = EDGE_SUBDIVISIONS + 2
    checked = 0
    for p in world:
        for n_id in p["neighbors"]:
            n = by_id[n_id]
            shared = [pt for pt in p["polygon"] if pt in n["polygon"]]
            assert len(shared) == expected_len, (p["id"], n_id, len(shared))
            checked += 1
    assert checked > 0
    print("OK: Alle Provinzflaechen teilen sich die komplette gewellte Kante mit ihren Nachbarn")


def test_edges_match_between_neighbors():
    """Die in 'edges' gespeicherte Grenzlinie zu einem Nachbarn muss mit
    der Grenzlinie identisch sein, die der Nachbar fuer die Gegenrichtung
    speichert (fuer die farbigen Territoriums-Grenzlinien wichtig)."""
    world = mapgen.generate_world(seed=5)
    by_id = {p["id"]: p for p in world}
    checked = 0
    for p in world:
        for neighbor_id, points in p["edges"]:
            if neighbor_id is None:
                continue
            neighbor = by_id[neighbor_id]
            neighbor_points_for_p = next(
                pts for nid, pts in neighbor["edges"] if nid == p["id"]
            )
            assert set(points) == set(neighbor_points_for_p), (p["id"], neighbor_id)
            checked += 1
    assert checked > 0
    print("OK: Gespeicherte Kanten stimmen zwischen beiden Nachbarn exakt ueberein")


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


def test_trade_sell_and_buy_food():
    gs = GameState(seed=8, map_seed=8)
    player = gs.current_player()
    player.gold = 50
    player.food = 25

    ok, msg = gs.sell_food(player)
    assert ok, msg
    assert player.food == 15
    assert player.gold == 54

    player.food = 1
    ok2, msg2 = gs.sell_food(player)
    assert not ok2  # nicht genug Nahrung

    player.gold = 3
    ok3, msg3 = gs.buy_food(player)
    assert not ok3  # nicht genug Gold

    player.gold = 20
    ok4, msg4 = gs.buy_food(player)
    assert ok4, msg4
    assert player.gold == 14
    assert player.food == 11
    print("OK: Handel beim Kraemer (Nahrung kaufen/verkaufen) funktioniert korrekt")


def test_full_turn_cycle_and_ai():
    gs = GameState(seed=3, map_seed=3)
    assert gs.current_player().id == 0
    gs.end_turn()  # Spieler -> KI (handelt + beendet ihren Zug automatisch) -> zurueck zum Spieler
    assert gs.current_player().id == 0 or gs.game_over is not None
    gs.end_turn()
    assert gs.turn_number >= 2 or gs.game_over is not None
    print("OK: Rundenwechsel inkl. KI-Zug laeuft ohne Fehler durch (grosse Karte)")


def test_ai_ends_its_own_turn_over_many_rounds():
    """Regressionstest fuer den frueheren Hänger: nach end_turn() muss
    die KI ihren Zug automatisch mitbeenden, so dass die Kontrolle
    direkt zum menschlichen Spieler zurueckkehrt - auch ueber viele
    aufeinanderfolgende Runden hinweg, ohne dass das Spiel bei der KI
    stecken bleibt."""
    gs = GameState(seed=11, map_seed=11)
    for _ in range(25):
        if gs.game_over is not None:
            break
        gs.end_turn()
        assert gs.current_player().is_human or gs.game_over is not None, (
            "Nach end_turn() sollte entweder wieder der Mensch am Zug sein "
            "oder das Spiel beendet sein - die KI darf nicht haengen bleiben."
        )
    print("OK: Die KI beendet ihren Zug ueber viele Runden hinweg zuverlaessig selbst")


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
    test_edges_match_between_neighbors()
    test_neighbors_are_symmetric_and_grid_based()
    test_game_state_builds_on_generated_world()
    test_income_and_research()
    test_research_completes_and_unlocks_building()
    test_movement_blocks_sea_and_allows_land()
    test_trade_sell_and_buy_food()
    test_full_turn_cycle_and_ai()
    test_ai_ends_its_own_turn_over_many_rounds()
    test_year_calculation()
    test_turn_limit_ends_game()
    print("\nAlle Tests erfolgreich.")
