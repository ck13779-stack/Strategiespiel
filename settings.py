# -*- coding: utf-8 -*-
"""
Spieleinstellungen: Grafik- und Audio-Optionen (wirksam) sowie
Kartenerzeugung und Nationswahl (vorerst Dummy-Platzhalter fuer eine
spaetere Version). Werden als einfache JSON-Datei neben dem Programm
gespeichert, damit sie zwischen Programmstarts erhalten bleiben.
"""
import json
import os

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

GRAPHICS_LEVELS = ["Niedrig", "Mittel", "Hoch"]

# Wirkt sich auf Texturdichte (Holzmaserung/Pergament-Sprenkel/Regal-
# Details), die Anzahl der Zwischenpunkte an Provinzkanten (glattere
# Kuesten bei hoeherer Stufe) und ob Gelaende-Symbole gezeichnet werden
# aus - siehe main.py/theme.py/mapgen.py.
GRAPHICS_PARAMS = {
    "Niedrig": {"texture_detail": 0.5, "edge_subdivisions": 2, "decorations": False},
    "Mittel": {"texture_detail": 1.0, "edge_subdivisions": 4, "decorations": True},
    "Hoch": {"texture_detail": 1.7, "edge_subdivisions": 7, "decorations": True},
}

# Dummy-Optionen fuer eine spaetere Version - werden gespeichert und im
# Menue angezeigt, wirken sich aber noch nicht auf das Spiel aus.
MAP_SIZE_OPTIONS = ["Klein", "Mittel", "Gross"]
MAP_CLIMATE_OPTIONS = ["Erdaehnlich", "Warm", "Kalt"]
NATION_OPTIONS = [
    {"name": "Koenigreich Azur", "color": (60, 120, 220)},
    {"name": "Kaiserreich Scharlach", "color": (200, 60, 60)},
    {"name": "Herzogtum Gold", "color": (200, 160, 50)},
    {"name": "Republik Smaragd", "color": (50, 140, 80)},
]


class Settings:
    def __init__(self):
        self.graphics_quality = "Mittel"
        self.master_volume = 80
        self.music_volume = 70
        self.effects_volume = 80

        # Dummy-Auswahlen (noch ohne Spielwirkung):
        self.map_size = "Mittel"
        self.map_climate = "Erdaehnlich"
        self.nation_index = 0

    # ---------- abgeleitete Werte ----------
    def graphics_params(self):
        return GRAPHICS_PARAMS[self.graphics_quality]

    def effective_music_volume(self):
        return (self.master_volume / 100.0) * (self.music_volume / 100.0)

    def effective_effects_volume(self):
        return (self.master_volume / 100.0) * (self.effects_volume / 100.0)

    # ---------- Speichern/Laden ----------
    def to_dict(self):
        return {
            "graphics_quality": self.graphics_quality,
            "master_volume": self.master_volume,
            "music_volume": self.music_volume,
            "effects_volume": self.effects_volume,
            "map_size": self.map_size,
            "map_climate": self.map_climate,
            "nation_index": self.nation_index,
        }

    def apply_dict(self, data):
        self.graphics_quality = data.get("graphics_quality", self.graphics_quality)
        if self.graphics_quality not in GRAPHICS_PARAMS:
            self.graphics_quality = "Mittel"
        self.master_volume = int(data.get("master_volume", self.master_volume))
        self.music_volume = int(data.get("music_volume", self.music_volume))
        self.effects_volume = int(data.get("effects_volume", self.effects_volume))
        self.map_size = data.get("map_size", self.map_size)
        self.map_climate = data.get("map_climate", self.map_climate)
        self.nation_index = int(data.get("nation_index", self.nation_index))

    def save(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
        except OSError:
            pass  # Einstellungen nicht speicherbar (z. B. schreibgeschuetzter Ordner) - kein Problem

    @classmethod
    def load(cls):
        settings = cls()
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            settings.apply_dict(data)
        except (OSError, ValueError):
            pass  # keine gespeicherten Einstellungen vorhanden - Standardwerte verwenden
        return settings
