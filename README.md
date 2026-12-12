# Strategiespiel-Prototyp (1300-1800)

Ein rundenbasierter Strategiespiel-Prototyp, inspiriert von:
- **Total War** fuer das Layout der Kampagnenkarte (Provinzen, Armeen, Rundenablauf)
- **Anno** fuer Stadtverwaltung und Wirtschaft (Gebaeude mit Produktionsboni)
- **Civilization** fuer den Technologiebaum (Voraussetzungen, Forschungspunkte, Freischaltungen)

Zeitlich angesiedelt zwischen 1300 und 1800 n. Chr. (drei Zeitalter:
Spaetmittelalter, Renaissance, Fruehe Neuzeit).

## Voraussetzungen

- Python 3.10 oder neuer: https://www.python.org/downloads/windows/
  (beim Installer unbedingt "Add Python to PATH" ankreuzen)
- Pygame installieren:

  ```
  pip install pygame
  ```

## Starten

Im Projektordner:

```
python main.py
```

Es oeffnet sich ein Fenster mit der Kampagnenkarte links und dem
Bedienpanel rechts.

## Steuerung

- **Provinz anklicken**: auswaehlen, Infos im rechten Panel ansehen.
- **"Armee bewegen"**: aktiviert den Bewegungsmodus; angrenzende
  Provinzen werden gruen markiert. Zielprovinz anklicken, um die
  Armee dorthin zu bewegen. Gehoert sie einem Gegner, kommt es zum
  automatisch berechneten Kampf. Rechte Maustaste bricht den Modus ab.
- **Gebaeude-Buttons**: erscheinen, sobald die Technologie dafuer
  erforscht ist und du genug Gold hast.
- **Technologie-Buttons**: starten die Forschung; der Fortschritt
  wird jede Runde automatisch erhoeht (abhaengig vom Forschungs-
  Einkommen deiner Staedte).
- **"Runde beenden"**: schliesst deinen Zug ab. Die KI (rotes Reich)
  zieht danach automatisch (Forschung, Bauen, gelegentliche Angriffe).

## Projektstruktur

- `game_data.py` - alle Spieldaten: Zeitalter, Technologiebaum,
  Gebaeude, Provinzen/Kampagnenkarte. Hier ergaenzt du am einfachsten
  neue Inhalte, ohne Code-Logik anfassen zu muessen.
- `models.py` - Datenklassen (Stadt, Armee, Provinz, Spieler) ohne
  Pygame-Abhaengigkeit.
- `game.py` - die Spielregeln: Einkommen, Forschung, Bauen, Bewegung,
  Kampf, Rundenwechsel, einfache KI.
- `main.py` - die Pygame-Oberflaeche (Zeichnen, Mausklicks).
- `test_game.py` - automatisierte Tests der Spiellogik
  (`python test_game.py`).

## Naechste sinnvolle Ausbaustufen

1. Mehr Provinzen / eine groessere Karte, evtl. mit echtem Hexraster.
2. Mehrere Einheitentypen (z. B. Infanterie, Kavallerie, spaeter
   Kanonen durch die Technologie "Schwarzpulver").
3. Bevoelkerungswachstum, das von der Nahrungsproduktion abhaengt.
4. Handel zwischen Provinzen/Spielern.
5. Speichern und Laden des Spielstands (z. B. als JSON).
6. Als eigenstaendige Windows-exe packen, z. B. mit PyInstaller:
   `pip install pyinstaller` und dann
   `pyinstaller --onefile --noconsole main.py`.
