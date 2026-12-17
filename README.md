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
- **Staedte und Doerfer als gestaltete Icons**: jede Landprovinz zeigt
  ihre Stadt als kleines Burg-Symbol (immer sichtbar, auch bei voller
  Weltuebersicht), die zugehoerigen Doerfer als kleine Haus-Symbole
  radial darum verteilt (erscheinen beim Hineinzoomen) - statt nur als
  Text im Pergament.

## Bebaubare Sechseck-Karte von Stadt und Dorf

Im Pergament (oben rechts) sind der Stadtname und die Dorfnamen jetzt
anklickbare Schaltflaechen. Ein Klick oeffnet die eigene, bebaubare
Sechseck-Karte dieser Siedlung:

- **Stadt**: 46 Felder (Zeilen 6-10-14-10-6, dadurch ein sechseckiger
  Umriss).
- **Dorf**: 23 Felder (Zeilen 3-5-7-5-3) - genau die Haelfte der
  Stadt-Feldanzahl.

Ein freies (helles) Feld anklicken waehlt es aus, rechts erscheint das
Baumenue mit allen aktuell verfuegbaren Gebaeuden (abhaengig von
erforschter Technologie und Gold) - ein Klick darauf errichtet es auf
dem gewaehlten Feld. Jede Stadt und jedes Dorf hat eine eigene,
unabhaengige Baukarte: ein Gebaeude kann pro Siedlung nur einmal gebaut
werden, aber z. B. kann sowohl die Stadt als auch jedes ihrer Doerfer
unabhaengig voneinander einen Kornspeicher haben. Doerfer tragen damit
jetzt genauso wie Staedte durch eigene Gebaeude zum Ertrag der
Provinz bei.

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

## Startbildschirm

Vor dem eigentlichen Spiel erscheint jetzt ein Hauptmenue (`menu.py`)
mit fuenf Bereichen:

1. **Kartenerzeugung** (Vorschau/Dummy) - Kartengroesse und Weltklima
   auswaehlbar, wird gespeichert, wirkt sich in dieser Version aber
   noch nicht auf die erzeugte Welt aus.
2. **Nation waehlen** (Vorschau/Dummy) - vier Reiche zur Auswahl,
   ebenfalls gespeichert, aber noch ohne Spielwirkung (du startest
   aktuell immer als blaues Reich gegen die rote KI).
3. **Grafikoptionen** (wirksam) - drei Detailstufen (Niedrig/Mittel/
   Hoch), die echte Auswirkungen haben: Texturdichte (Holz/Pergament/
   Zeitung/Kraemerladen), Anzahl der Zwischenpunkte an Kuesten-/
   Provinzgrenzen (glattere Kuesten bei hoeherer Stufe) und ob
   Gelaende-Symbole gezeichnet werden.
4. **Audio-Optionen** (wirksam) - drei Schieberegler: Gesamt-, Musik-
   und Effektlautstaerke. Ein kurzer, prozedural erzeugter Klickton
   ist beim Klicken sofort hoerbar; die Musik-Lautstaerke ist technisch
   vorbereitet, sobald ein Musikstueck hinterlegt wird (noch keines
   vorhanden).
5. **Handbuch** - kurze, scrollbare Erklaerung aller Funktionen und
   Mechaniken (Rundenablauf, Karte, Wirtschaft, Forschung, Handel,
   Militaer, Sieg, Steuerung).

Einstellungen werden automatisch in `settings.json` neben dem
Programm gespeichert und beim naechsten Start wieder geladen.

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
- `main.py` - die Pygame-Oberflaeche (Zeichnen, Mausklicks) und der
  Programmeinstieg (`main()`), der Menue und Spiel verbindet.
- `menu.py` - der Startbildschirm mit allen fuenf Bereichen.
- `settings.py` - Einstellungen (Grafik/Audio/Dummy-Auswahlen),
  Speichern/Laden als `settings.json`.
- `audio.py` - Lautstaerke-Verwaltung und der prozedural erzeugte
  Klickton.
- `test_game.py` - automatisierte Tests der Spiellogik
  (`python test_game.py`).
- `menu_headless_check.py` / `integration_check.py` - Tests fuer das
  Menue bzw. den kompletten Start-/Uebergabepfad ins Spiel.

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
