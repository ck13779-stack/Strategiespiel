# Echte Windows-.exe automatisch bauen lassen (ohne eigenes Windows noetig)

Dieser Ordner enthaelt neben dem Spielcode eine Datei
`.github/workflows/build-windows.yml`. Das ist eine Bauanleitung fuer
GitHub Actions: GitHub startet damit automatisch einen echten
Windows-Server, installiert Python und Pygame, baut die `.exe` und
stellt sie dir zum Download bereit. Du brauchst dafuer kein eigenes
Windows und musst nichts lokal installieren.

## Schritt fuer Schritt

1. **Kostenloses GitHub-Konto** erstellen (falls noch nicht vorhanden):
   https://github.com/signup

2. **Neues Repository anlegen:**
   - Auf github.com oben rechts auf "+" -> "New repository".
   - Einen Namen vergeben, z. B. `strategiespiel`.
   - Sichtbarkeit "Private" oder "Public" ist beides in Ordnung.
   - "Create repository" klicken.

3. **Dateien hochladen:**
   - Auf der leeren Repository-Seite auf "uploading an existing file"
     klicken.
   - **Den kompletten Inhalt dieses Ordners** hineinziehen, also auch
     den (versteckten) Unterordner `.github` mit der Datei darin.
     Falls dein Dateimanager `.github` nicht anzeigt oder GitHub den
     Ordner beim Drag-and-drop nicht uebernimmt, lege im Browser
     direkt eine neue Datei mit dem Pfad
     `.github/workflows/build-windows.yml` an ("Create new file",
     den Pfad inklusive Schraegstrichen eintippen) und fuege den
     Inhalt der mitgelieferten Datei dort ein.
   - Unten auf "Commit changes" klicken.

4. **Build starten:**
   - Oben im Repository auf den Reiter "Actions" klicken.
   - Falls Actions bestaetigt werden muss, auf "I understand my
     workflows, go ahead and enable them" klicken.
   - Der Workflow "Windows-EXE bauen" sollte automatisch durch den
     Upload bereits gestartet sein (gelber Punkt = laeuft, gruener
     Haken = fertig). Falls nicht, links auf den Workflow-Namen und
     dann rechts auf "Run workflow" klicken.
   - Das Ganze dauert etwa 2-4 Minuten.

5. **Fertige .exe herunterladen:**
   - Auf den abgeschlossenen (gruenen) Lauf klicken.
   - Ganz unten bei "Artifacts" liegt eine Datei
     `Reiche_1300_1800-windows` zum Download.
   - Herunterladen und entpacken: darin liegt `Reiche_1300_1800.exe` -
     fertig kompiliert auf einem echten Windows-System, direkt
     lauffaehig per Doppelklick.

## Falls der Build fehlschlaegt

Klicke auf den roten (fehlgeschlagenen) Lauf und dann auf den
jeweiligen Schritt, um die Fehlermeldung zu sehen. Schick sie mir,
dann schaue ich sie mir an. Meistens hilft es schon, den Workflow
einfach erneut zu starten (manchmal gibt es kurzzeitige Probleme bei
GitHub selbst).

## Spaeter Aenderungen bauen lassen

Jedes Mal, wenn du eine Datei im Repository aenderst und "Commit
changes" klickst (push auf den Branch `main`), baut GitHub automatisch
eine neue `.exe`. Du findest sie wieder unter "Actions" -> letzter
Lauf -> "Artifacts".
