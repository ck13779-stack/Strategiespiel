# -*- coding: utf-8 -*-
"""Einfache Tests fuer die Spiellogik, ohne Pygame."""
from game import GameState


def test_basic_setup():
    gs = GameState(seed=1)
    assert len(gs.provinces) == 8
    assert gs.provinces[0].owner_id == 0
    assert gs.provinces[6].owner_id == 1
    assert gs.current_player().id == 0
    print("OK: Grundaufbau korrekt")


def test_income_and_research():
    gs = GameState(seed=1)
    player = gs.current_player()
    gold_before = player.gold
    gold, food, research = gs.collect_income(player)
    assert player.gold == gold_before + gold
    assert gold > 0 and food > 0 and research > 0

    ok, msg = gs.start_research(player, "landwirtschaft")
    assert ok, msg
    # Falsche Reihenfolge darf nicht gehen (Voraussetzung fehlt)
    ok2, msg2 = gs.start_research(player, "bankwesen")
    assert not ok2
    print("OK: Einkommen und Forschungsregeln korrekt")


def test_research_completes_and_unlocks_building():
    gs = GameState(seed=1)
    player = gs.current_player()
    gs.start_research(player, "landwirtschaft")
    # genug Forschungspunkte simulieren
    player.research_points = 1000
    gs.advance_research(player)
    assert "landwirtschaft" in player.researched
    assert player.current_research is None
    assert player.has_building_unlocked("kornspeicher", gs.tech_defs)

    prov = gs.provinces[0]
    player.gold = 1000
    ok, msg = gs.build_building(player, prov, "kornspeicher")
    assert ok, msg
    assert "kornspeicher" in prov.city.buildings
    print("OK: Forschung schaltet Gebaeude frei, Bau funktioniert")


def test_movement_and_conquest_neutral():
    gs = GameState(seed=1)
    player = gs.current_player()
    army = gs.provinces[0].army
    assert army.owner_id == 0

    # Provinz 2 ist neutral -> kampflose Eroberung
    ok, msg = gs.move_army(player, army, 2)
    assert ok, msg
    assert gs.provinces[2].owner_id == 0
    assert gs.provinces[2].army is army
    assert gs.provinces[0].army is None
    assert army.moves_left == 0

    # Zweite Bewegung in derselben Runde darf nicht gehen
    ok2, msg2 = gs.move_army(player, army, 4)
    assert not ok2
    print("OK: Bewegung und kampflose Eroberung funktionieren")


def test_battle_resolution():
    gs = GameState(seed=2)
    player = gs.current_player()
    army = gs.provinces[0].army
    # Weit ueberlegene Armee gegen die KI-Armee in Provinz 6 testen,
    # dafuer erst zwei Felder naeher heranziehen.
    army.strength = 100
    gs.provinces[0].army = None
    gs.provinces[4].army = army
    army.province_id = 4
    army.moves_left = 1

    ok, msg = gs.move_army(player, army, 6)
    assert ok
    assert gs.provinces[6].owner_id == 0, "Ueberlegene Armee sollte die Provinz erobern"
    print("OK: Kampfaufloesung funktioniert (Sieg erwartet)")


def test_full_turn_cycle_and_ai():
    gs = GameState(seed=3)
    assert gs.current_player().id == 0
    gs.end_turn()  # Spieler -> KI, KI-Zug wird automatisch ausgefuehrt
    assert gs.current_player().id == 1 or gs.current_player().id == 0
    gs.end_turn()
    assert gs.turn_number >= 1
    print("OK: Rundenwechsel inkl. KI-Zug laeuft ohne Fehler durch")


def test_victory_detection():
    gs = GameState(seed=4)
    for prov in gs.provinces.values():
        prov.owner_id = 0
    gs._check_victory()
    assert gs.game_over == 0
    print("OK: Siegbedingung wird erkannt")


if __name__ == "__main__":
    test_basic_setup()
    test_income_and_research()
    test_research_completes_and_unlocks_building()
    test_movement_and_conquest_neutral()
    test_battle_resolution()
    test_full_turn_cycle_and_ai()
    test_victory_detection()
    print("\nAlle Tests erfolgreich.")
