# Strategiespiel-Prototyp (1300-1800)

Ein rundenbasierter Strategiespiel-Prototyp, inspiriert von:
- **Total War** fuer das Layout der Kampagnenkarte (Provinzen, Armeen, Rundenablauf)
- **Anno** fuer Stadtverwaltung und Wirtschaft (Staedte, Doerfer, Gebaeude mit Produktionsboni)
- **Civilization** fuer den Technologiebaum (Voraussetzungen, Forschungspunkte, Freischaltungen)

Zeitlich angesiedelt zwischen 1300 und 1800 n. Chr. (drei Zeitalter:
Spaetmittelalter, Renaissance, Fruehe Neuzeit).

## Kartenoptik & Layout (Stand: natuerlichere Karte)

- Die Karte nimmt bewusst nicht die ganze Tischflaeche ein: **3/4 der
  Breite, 4/5 der Hoehe** - ringsum bleibt Holz sichtbar, rechts
  entsteht eine eigene Spalte fuer Pergament, Foliant, Waage,
  Muenzstapel und Rundenknopf (einheitliche Breite, gleichmaessige
  Abstaende).
- **Natuerlichere Kuesten/Grenzen**: Provinz- und Kuestenlinien sind
  nicht mehr scharfkantig, sondern sanft geschwungen (Kuesten deutlich
  welliger als Grenzen im Landesinneren) - wirkt wie eine echte
  historische Landkarte statt eines Rasters.
- **Territorien als farbige Grenzlinien**: Die Zugehoerigkeit einer
  Provinz zu einem Reich wird nicht mehr in die Flaeche eingefaerbt,
  sondern als dicke farbige Linie um das jeweilige Staatsgebiet gezogen
  (wie die politische Grenze auf einer physischen Karte). Die
  Gelaendefarbe (Klimazone) bleibt dadurch rein und gut lesbar.
- **Detailreichere Texturen**: kleine, klimaabhaengige
  Gelaende-Symbole (Baeumchen, Grasbueschel, Duenenboegen,
  Schneekristalle, Wellenlinien auf dem Meer) - erscheinen automatisch,
  sobald man etwas hineinzoomt.

## Die Weltkarte

Die Karte wird bei jedem Spielstart **prozedural erzeugt** (siehe
`mapgen.py`): ein Raster aus 300 Feldern (25 x 12), davon immer genau
**200 Landprovinzen und 100 Meeresfelder**. Ueber ein paar zufaellige
"Kontinentzentren" plus ein einfaches Rauschfeld entstehen zusammen-
haengende Landmassen statt zufaellig verstreuter Inseln.

Die Klimazone jeder Landprovinz richtet sich nach dem Breitengrad -
aehnlich der Erde: tropischer Regenwald am Aequator, Wueste/Savanne in
den Subtropen (~30 Grad), gemaessigte Zone/Steppe in mittleren
Breiten, Taiga und Tundra/Arktis an den Polen. Ein zweites Rauschfeld
("Feuchtigkeit") sorgt dafuer, dass z. B. nicht jede subtropische
Provinz automatisch Wueste ist, sondern manche auch Savanne.

Jede Landprovinz hat **eine Stadt und 1 bis 3 Doerfer**; wie viele
Doerfer es werden, haengt von der Provinzgroesse und der Fruchtbarkeit
der Klimazone ab (z. B. bekommen gemaessigte/tropische Provinzen
tendenziell mehr Doerfer als Wueste oder Tundra). Stadt- und Dorfnamen
werden ebenfalls prozedural erzeugt.

## Optik: Kartentisch

Die Oberflaeche (`theme.py`, `main.py`) ist als historischer Kartentisch
gestaltet und laeuft im Vollbild bei 1920 x 1080 Pixeln:

- **Tischplatte**: eine prozedural erzeugte Holzmaserung fuellt das
  ganze Bild.
- **Weltkarte**: liegt als Pergament auf dem Tisch. Die Provinzen sind
  echte, lueckenlos aneinanderstossende Flaechen (wie auf einer
  richtigen Landkarte) statt blosser Punkte - benachbarte Provinzen
  teilen sich exakt ihre Eckpunkte.
- **Taschenuhr** oben links auf dem Tisch: zeigt die aktuelle
  Systemzeit (automatisch deine Zeitzone) als Zeigeruhr, darunter haengt
  ein kleines Schild mit der aktuellen Jahreszahl im Spiel.
- **Kleines Pergament** oben rechts: zeigt die Daten der gerade
  ausgewaehlten Provinz (Besitzer, Klima, Doerfer, Ertrag, Gebaeude,
  Armee-/Bauaktionen) sowie Jahr/Runde/Ressourcen.
- **Foliant** darunter: geschlossen nur ein kleines Symbol: ein Klick
  klappt ihn auf und zeigt links den gesamten Technologiebaum, rechts
  Details zur gerade laufenden Forschungsaufgabe (Fortschrittsbalken,
  freigeschaltetes Gebaeude, Voraussetzungen). Ein Klick ausserhalb des
  Foliannten oder auf das "X" klappt ihn wieder zu.
- **"Runde beenden"** unten rechts.
- **Ereignis-Log als gefaltete Zeitung** ("Der Reichsbote") unten auf
  dem Tisch: Kopfzeile ueber beide Spalten, darunter die letzten
  Ereignisse zweispaltig mit einer Faltung in der Mitte.
- **Kaufmannswaage** unten rechts (oberhalb des Rundenknopfs): ein
  Klick oeffnet den Kraemerladen, ein Handelsfenster im Laden-Stil
  (Regal mit Saecken/Kruegen, hoelzerne Theke). Dort lässt sich
  Nahrung gegen Gold kaufen oder verkaufen (mit kleinem Aufschlag des
  Haendlers). Darunter liegt ein **Muenzstapel**, der das aktuelle
  Vermoegen (Gold) anzeigt.

**Karte zoomen & verschieben:** Mausrad zoomt (vom Komplettueberblick
ueber alle Provinzen bis auf ca. 3x3 Provinzen heran), zentriert auf
die Position des Mauszeigers. Mit gedrueckter linker Maustaste laesst
sich die Karte verschieben (ziehen statt klicken); ein einfacher Klick
waehlt weiterhin eine Provinz aus. Die Karte laesst sich dabei nicht
ueber den Kartenrand hinaus verschieben.

**Taste Esc** beendet das Spiel (wichtig im Vollbildmodus, der keinen
Fensterrahmen mit Schliessen-Knopf hat).

Die Kampagne dauert maximal 1000 Runden, wobei zwei Runden einem Jahr
entsprechen - das Spiel laeuft also vom Jahr 1300 bis maximal 1799.
Wird bis dahin nicht die gesamte Karte erobert, gewinnt automatisch,
wer zu diesem Zeitpunkt die meisten Provinzen haelt (bei Gleichstand:
unentschieden).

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

## Hinweis: KI beendet ihren Zug jetzt automatisch

Frueher blieb das Spiel nach einem Klick auf "Runde beenden" quasi bei
der KI "haengen" (sie handelte, beendete ihren eigenen Zug aber nie,
der Knopf ist nur fuer menschliche Spieler aktiv). Das ist behoben:
`end_turn()` laeuft jetzt so lange automatisch weiter, bis wieder ein
menschlicher Spieler am Zug ist oder das Spiel endet - ein einziger
Klick auf "Runde beenden" reicht also, auch um ganze Partien ueber
viele Runden hinweg automatisiert zu testen (siehe
`test_ai_ends_its_own_turn_over_many_rounds` in `test_game.py`).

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
