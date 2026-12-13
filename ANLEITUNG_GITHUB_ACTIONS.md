# Echte Windows-.exe automatisch bauen lassen (ohne eigenes Windows noetig)

Dieser Ordner enthaelt neben dem Spielcode eine Datei
`.github/workflows/build-windows.yml`. Das ist eine Bauanleitung fuer
GitHub Actions: GitHub startet damit automatisch einen echten
Windows-Server, installiert Python und Pygame, baut die `.exe` und
stellt sie dir zum Download bereit.

## Schritt fuer Schritt

1. Kostenloses GitHub-Konto erstellen: https://github.com/signup
2. Neues Repository anlegen (Name frei waehlbar, z. B. `strategiespiel`).
3. Den kompletten Inhalt dieses Ordners hochladen (auch den
   versteckten Unterordner `.github`!) und committen.
4. Im Reiter "Actions" laeuft der Build automatisch (2-4 Minuten).
5. Im fertigen (gruenen) Lauf unter "Artifacts" die Datei
   `Reiche_1300_1800-windows` herunterladen und entpacken - darin
   liegt die fertige `Reiche_1300_1800.exe`.

Bei Problemen: Fehlermeldung aus dem roten Lauf kopieren und mir
schicken.
