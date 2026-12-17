# -*- coding: utf-8 -*-
"""
Startbildschirm (Hauptmenue) mit fuenf Bereichen:
1. Kartenerzeugung (Dummy - wird gespeichert, wirkt sich noch nicht aus)
2. Nationswahl (Dummy - wird gespeichert, wirkt sich noch nicht aus)
3. Grafikoptionen (wirksam: Detailstufe fuer Texturen/Kuestenlinien/
   Gelaende-Symbole)
4. Audio-Optionen (wirksam: Gesamt-, Musik- und Effektlautstaerke)
5. Handbuch (kurze Erklaerung aller Funktionen/Mechaniken)

Nutzt dieselbe Kartentisch-Optik (Holz/Pergament) wie das Spiel selbst,
damit der Uebergang vom Menue ins Spiel stimmig wirkt.
"""
import pygame

import theme
from settings import (
    GRAPHICS_LEVELS, MAP_SIZE_OPTIONS, MAP_CLIMATE_OPTIONS, NATION_OPTIONS,
)

WIDTH, HEIGHT = 1920, 1080

PANEL_RECT = pygame.Rect(0, 0, 1100, 760)
PANEL_RECT.center = (WIDTH // 2, HEIGHT // 2 + 20)

TEXT_COLOR = (236, 228, 210)
MUTED_COLOR = (190, 175, 150)  # heller, gedaempfter Text auf DUNKLEM Untergrund (z. B. Buttons)
NOTE_COLOR = (100, 80, 54)  # gedaempfter Text auf dem HELLEN Pergament-Hintergrund
INK = theme.WATCH_INK
GOLD = (222, 180, 90)
HIGHLIGHT = (90, 190, 110)


class Button:
    def __init__(self, rect, label, callback, enabled=True, selected=False):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.callback = callback
        self.enabled = enabled
        self.selected = selected

    def draw(self, surface, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos) and self.enabled
        if self.selected:
            color = HIGHLIGHT
        elif hovered:
            color = (98, 74, 48)
        else:
            color = (74, 56, 38)
        if not self.enabled:
            color = (55, 50, 44)
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        pygame.draw.rect(surface, (30, 22, 14), self.rect, 2, border_radius=6)
        text_color = (20, 20, 20) if self.selected else (TEXT_COLOR if self.enabled else MUTED_COLOR)
        text = font.render(self.label, True, text_color)
        surface.blit(text, text.get_rect(center=self.rect.center))

    def handle_click(self, pos, sound_manager=None):
        if self.enabled and self.rect.collidepoint(pos):
            if sound_manager:
                sound_manager.play_click()
            self.callback()
            return True
        return False


class Slider:
    """Ein einfacher horizontaler Schieberegler fuer Werte von 0 bis 100."""

    def __init__(self, rect, value, on_change):
        self.rect = pygame.Rect(rect)
        self.value = value
        self.on_change = on_change
        self.dragging = False

    def _set_from_mouse(self, mx):
        t = (mx - self.rect.x) / self.rect.width
        t = max(0.0, min(1.0, t))
        self.value = round(t * 100)
        self.on_change(self.value)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self._set_from_mouse(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_mouse(event.pos[0])
            return True
        return False

    def draw(self, surface, font):
        track = self.rect
        pygame.draw.rect(surface, (90, 70, 46), track, border_radius=5)
        pygame.draw.rect(surface, INK, track, 1, border_radius=5)
        fill_w = int(track.width * (self.value / 100.0))
        if fill_w > 0:
            fill_rect = pygame.Rect(track.x, track.y, fill_w, track.height)
            pygame.draw.rect(surface, theme.BRASS_LIGHT, fill_rect, border_radius=5)
        handle_x = track.x + fill_w
        pygame.draw.circle(surface, theme.BRASS_DARK, (handle_x, track.centery), track.height // 2 + 4)
        pygame.draw.circle(surface, theme.BRASS_LIGHT, (handle_x, track.centery), track.height // 2 + 1)
        value_text = font.render(str(self.value), True, INK)
        surface.blit(value_text, value_text.get_rect(midleft=(track.right + 14, track.centery)))


MANUAL_SECTIONS = [
    ("Rundenablauf", [
        "Du und die KI wechselt euch rundenweise ab.",
        "\"Runde beenden\" schliesst deinen Zug ab - die KI zieht danach",
        "automatisch (auch ueber mehrere Runden hinweg).",
        "Zwei Runden entsprechen einem Spieljahr (1300 bis hoechstens 1799).",
    ]),
    ("Die Karte", [
        "Mausrad: zoomen (von der Weltuebersicht bis auf wenige Provinzen).",
        "Linke Maustaste gedrueckt halten und ziehen: Karte verschieben.",
        "Kurzer Klick: Provinz auswaehlen - Infos erscheinen oben rechts.",
        "Farbige Linien um Gebiete zeigen, wem sie gehoeren.",
        "Klimazonen (Farbe/Symbole) reichen von Regenwald am Aequator bis",
        "Tundra an den Polen - jede Landprovinz hat eine Stadt und Doerfer.",
    ]),
    ("Wirtschaft & Gebaeude", [
        "Jede Stadt/jedes Dorf erwirtschaftet jede Runde Gold, Nahrung und",
        "Forschungspunkte - abhaengig von Klima und Groesse.",
        "Im Pergament (oben rechts) lassen sich freigeschaltete Gebaeude",
        "bauen, die diesen Ertrag weiter steigern.",
    ]),
    ("Forschung (Foliant)", [
        "Das Buch-Symbol oeffnet den Technologiebaum.",
        "Links: alle Technologien nach Zeitalter sortiert, anklicken startet",
        "die Forschung. Rechts: Fortschritt und Nutzen der laufenden Forschung.",
        "Neue Technologien schalten meist ein neues Gebaeude frei.",
    ]),
    ("Handel (Kraemerladen)", [
        "Die Waage unten rechts oeffnet den Kraemerladen.",
        "Dort laesst sich Nahrung gegen Gold kaufen oder verkaufen -",
        "nuetzlich bei Nahrungsmangel oder -ueberschuss.",
        "Der Muenzstapel darunter zeigt dein aktuelles Vermoegen.",
    ]),
    ("Armeen & Kampf", [
        "Eine eigene Provinz mit Armee anklicken, dann \"Armee bewegen\".",
        "Danach eine gruen markierte Nachbarprovinz anklicken, um dorthin",
        "zu ziehen - neutrales/fremdes Land wird so erobert oder bekaempft.",
        "Meeresfelder sind ohne Flotte (noch) nicht befahrbar.",
    ]),
    ("Sieg & Spielende", [
        "Wer alle Provinzen erobert, gewinnt sofort.",
        "Andernfalls endet die Partie spaetestens im Jahr 1799 - dann",
        "gewinnt, wer die meisten Provinzen haelt (bei Gleichstand:",
        "unentschieden).",
    ]),
    ("Sonstige Steuerung", [
        "Esc beendet das Spiel (wichtig im Vollbildmodus).",
        "Die Taschenuhr oben links zeigt deine echte Uhrzeit plus das",
        "aktuelle Spieljahr.",
    ]),
]


class MenuApp:
    """Verwaltet alle Menue-Bildschirme in einem gemeinsamen Zustand.
    run() blockiert, bis der Mensch ein neues Spiel startet oder das
    Programm beendet, und gibt dann 'start' bzw. 'quit' zurueck."""

    def __init__(self, screen, clock, settings, sound_manager):
        self.screen = screen
        self.clock = clock
        self.settings = settings
        self.sound = sound_manager

        self.font_small = pygame.font.SysFont("georgia,garamond,arial", 16)
        self.font = pygame.font.SysFont("georgia,garamond,arial", 20)
        self.font_bold = pygame.font.SysFont("georgia,garamond,arial", 24, bold=True)
        self.font_title = pygame.font.SysFont("georgia,garamond,arial", 48, bold=True)
        self.font_section = pygame.font.SysFont("georgia,garamond,arial", 22, bold=True)

        gp = settings.graphics_params()
        self.wood_texture = theme.generate_wood_texture(WIDTH, HEIGHT, seed=11, detail=gp["texture_detail"])
        self.panel_texture = theme.generate_parchment_texture(
            PANEL_RECT.width, PANEL_RECT.height, seed=20, detail=gp["texture_detail"],
        )

        self.state = "main"
        self.manual_scroll = 0
        self.buttons = []
        self.sliders = []
        self.result = None

    # ---------------- Hilfen ----------------
    def rebuild_textures(self):
        gp = self.settings.graphics_params()
        self.wood_texture = theme.generate_wood_texture(WIDTH, HEIGHT, seed=11, detail=gp["texture_detail"])
        self.panel_texture = theme.generate_parchment_texture(
            PANEL_RECT.width, PANEL_RECT.height, seed=20, detail=gp["texture_detail"],
        )

    def go(self, state):
        self.state = state
        self.manual_scroll = 0

    def start_game(self):
        self.settings.save()
        self.result = "start"

    def quit_app(self):
        self.settings.save()
        self.result = "quit"

    # ---------------- Zeichnen: Rahmen ----------------
    def draw_frame(self, title):
        self.screen.blit(self.wood_texture, (0, 0))
        self.screen.blit(self.panel_texture, PANEL_RECT)
        pygame.draw.rect(self.screen, theme.PARCHMENT_EDGE, PANEL_RECT, 2, border_radius=4)

        heading = self.font_title.render("Reiche 1300-1800", True, TEXT_COLOR)
        self.screen.blit(heading, heading.get_rect(midtop=(WIDTH // 2, 40)))

        if title:
            sub = self.font_bold.render(title, True, INK)
            self.screen.blit(sub, sub.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 24)))

    def add_back_button(self, label="Zurueck"):
        rect = pygame.Rect(PANEL_RECT.x + 24, PANEL_RECT.bottom - 70, 200, 46)
        btn = Button(rect, label, lambda: self.go("main"))
        btn.draw(self.screen, self.font, pygame.mouse.get_pos())
        self.buttons.append(btn)

    # ---------------- Bildschirme ----------------
    def draw_main(self):
        self.draw_frame(None)
        intro = self.font.render("Waehle eine Einstellung oder starte direkt ein neues Spiel.", True, INK)
        self.screen.blit(intro, intro.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 30)))

        entries = [
            ("Neues Spiel starten", self.start_game, True),
            ("Kartenerzeugung (Vorschau)", lambda: self.go("map"), False),
            ("Nation waehlen (Vorschau)", lambda: self.go("nation"), False),
            ("Grafikoptionen", lambda: self.go("graphics"), False),
            ("Audio-Optionen", lambda: self.go("audio"), False),
            ("Handbuch", lambda: self.go("manual"), False),
            ("Spiel beenden", self.quit_app, False),
        ]
        btn_w = 420
        y = PANEL_RECT.y + 100
        for label, callback, primary in entries:
            rect = pygame.Rect(0, y, btn_w, 56 if primary else 48)
            rect.centerx = PANEL_RECT.centerx
            btn = Button(rect, label, callback)
            btn.draw(self.screen, self.font_bold if primary else self.font, pygame.mouse.get_pos())
            self.buttons.append(btn)
            y += (56 if primary else 48) + 16

    def draw_map_dummy(self):
        self.draw_frame("Kartenerzeugung (Vorschau)")
        note = self.font_small.render(
            "Diese Auswahl wird gespeichert, wirkt sich in dieser Version aber noch",
            True, NOTE_COLOR,
        )
        self.screen.blit(note, note.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 70)))
        note2 = self.font_small.render(
            "nicht auf die erzeugte Welt aus - eine spaetere Version baut darauf auf.",
            True, NOTE_COLOR,
        )
        self.screen.blit(note2, note2.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 92)))

        y = PANEL_RECT.y + 150
        y = self._option_row("Kartengroesse", MAP_SIZE_OPTIONS, self.settings.map_size,
                              lambda v: setattr(self.settings, "map_size", v), y)
        y += 30
        y = self._option_row("Klima der Welt", MAP_CLIMATE_OPTIONS, self.settings.map_climate,
                              lambda v: setattr(self.settings, "map_climate", v), y)

        self.add_back_button()

    def _option_row(self, label, options, current, setter, y):
        label_text = self.font_bold.render(label + ":", True, INK)
        self.screen.blit(label_text, (PANEL_RECT.x + 60, y))
        x = PANEL_RECT.x + 60
        row_y = y + 36
        for opt in options:
            w = max(120, self.font.size(opt)[0] + 30)
            rect = pygame.Rect(x, row_y, w, 42)
            btn = Button(rect, opt, lambda v=opt: setter(v), selected=(current == opt))
            btn.draw(self.screen, self.font, pygame.mouse.get_pos())
            self.buttons.append(btn)
            x += w + 14
        return row_y + 42

    def draw_nation_dummy(self):
        self.draw_frame("Nation waehlen (Vorschau)")
        note = self.font_small.render(
            "Auch diese Auswahl ist noch ein Platzhalter: im Spiel startest du",
            True, NOTE_COLOR,
        )
        self.screen.blit(note, note.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 70)))
        note2 = self.font_small.render(
            "aktuell unabhaengig davon immer als blaues Reich gegen die rote KI.",
            True, NOTE_COLOR,
        )
        self.screen.blit(note2, note2.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 92)))

        card_w, card_h = 460, 90
        y = PANEL_RECT.y + 150
        for idx, nation in enumerate(NATION_OPTIONS):
            rect = pygame.Rect(0, y, card_w, card_h)
            rect.centerx = PANEL_RECT.centerx
            selected = idx == self.settings.nation_index
            color = HIGHLIGHT if selected else (74, 56, 38)
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            pygame.draw.rect(self.screen, (30, 22, 14), rect, 2, border_radius=8)
            pygame.draw.circle(self.screen, nation["color"], (rect.x + 50, rect.centery), 22)
            pygame.draw.circle(self.screen, (20, 20, 20), (rect.x + 50, rect.centery), 22, 2)
            name_color = (20, 20, 20) if selected else TEXT_COLOR
            name_text = self.font_bold.render(nation["name"], True, name_color)
            self.screen.blit(name_text, name_text.get_rect(midleft=(rect.x + 90, rect.centery)))

            btn = Button(rect, "", (lambda i=idx: setattr(self.settings, "nation_index", i)))
            self.buttons.append(btn)
            y += card_h + 16

        self.add_back_button()

    def draw_graphics(self):
        self.draw_frame("Grafikoptionen")
        note = self.font_small.render(
            "Wirkt sich auf Texturdichte, Kuestenglaettung und Gelaende-Symbole aus.",
            True, NOTE_COLOR,
        )
        self.screen.blit(note, note.get_rect(midtop=(PANEL_RECT.centerx, PANEL_RECT.y + 70)))

        y = PANEL_RECT.y + 150
        label_text = self.font_bold.render("Detailstufe:", True, INK)
        self.screen.blit(label_text, (PANEL_RECT.x + 60, y))
        x = PANEL_RECT.x + 60
        row_y = y + 36
        for level in GRAPHICS_LEVELS:
            w = 160
            rect = pygame.Rect(x, row_y, w, 46)
            btn = Button(
                rect, level, lambda v=level: self._set_graphics(v),
                selected=(self.settings.graphics_quality == level),
            )
            btn.draw(self.screen, self.font, pygame.mouse.get_pos())
            self.buttons.append(btn)
            x += w + 16

        desc_y = row_y + 70
        descriptions = {
            "Niedrig": "Einfache Texturen, gerade Kuestenlinien, keine Gelaende-Symbole - fluessig auf schwacher Hardware.",
            "Mittel": "Ausgewogene Texturdetails und sanft geschwungene Kuesten mit Gelaende-Symbolen.",
            "Hoch": "Feinste Texturdichte, besonders glatte Kuestenlinien, mehr Details.",
        }
        desc = self.font_small.render(descriptions[self.settings.graphics_quality], True, NOTE_COLOR)
        self.screen.blit(desc, (PANEL_RECT.x + 60, desc_y))

        self.add_back_button()

    def _set_graphics(self, level):
        self.settings.graphics_quality = level
        self.rebuild_textures()

    def draw_audio(self):
        self.draw_frame("Audio-Optionen")

        rows = [
            ("Gesamtlautstaerke", "master_volume"),
            ("Musik", "music_volume"),
            ("Effekte", "effects_volume"),
        ]
        y = PANEL_RECT.y + 120
        self.sliders = []
        for label, attr in rows:
            label_text = self.font_bold.render(label + ":", True, INK)
            self.screen.blit(label_text, (PANEL_RECT.x + 60, y))
            slider_rect = pygame.Rect(PANEL_RECT.x + 320, y + 4, 420, 20)

            def make_setter(a):
                def setter(v):
                    setattr(self.settings, a, v)
                    self.sound.apply_music_volume()
                return setter

            slider = Slider(slider_rect, getattr(self.settings, attr), make_setter(attr))
            slider.draw(self.screen, self.font_small)
            self.sliders.append(slider)
            y += 70

        hint = self.font_small.render(
            "Effekte: hoerbar beim Klicken. Musik: Lautstaerke ist vorbereitet,", True, NOTE_COLOR,
        )
        self.screen.blit(hint, (PANEL_RECT.x + 60, y + 10))
        hint2 = self.font_small.render(
            "sobald in einer spaeteren Version Musik hinterlegt wird.", True, NOTE_COLOR,
        )
        self.screen.blit(hint2, (PANEL_RECT.x + 60, y + 32))

        if not self.sound.enabled:
            warn = self.font_small.render(
                "Hinweis: Auf diesem System wurde kein Audiogeraet gefunden - lautlos.",
                True, (150, 60, 40),
            )
            self.screen.blit(warn, (PANEL_RECT.x + 60, y + 60))

        self.add_back_button()

    def draw_manual(self):
        self.draw_frame("Handbuch")
        content_rect = pygame.Rect(
            PANEL_RECT.x + 50, PANEL_RECT.y + 110, PANEL_RECT.width - 100, PANEL_RECT.height - 190,
        )
        prev_clip = self.screen.get_clip()
        self.screen.set_clip(content_rect)

        y = content_rect.y - self.manual_scroll
        for title, lines in MANUAL_SECTIONS:
            title_text = self.font_section.render(title, True, theme.BRASS_DARK)
            self.screen.blit(title_text, (content_rect.x, y))
            y += 30
            for line in lines:
                text = self.font_small.render(line, True, INK)
                self.screen.blit(text, (content_rect.x + 10, y))
                y += 22
            y += 18

        self.total_manual_height = y + self.manual_scroll - content_rect.y
        self.screen.set_clip(prev_clip)

        pygame.draw.rect(self.screen, theme.PARCHMENT_EDGE, content_rect, 1)
        scroll_hint = self.font_small.render("Mausrad: scrollen", True, NOTE_COLOR)
        self.screen.blit(scroll_hint, (content_rect.x, content_rect.bottom + 8))

        self.add_back_button()

    # ---------------- Haupt-Render/Event-Dispatch ----------------
    def draw(self):
        self.buttons = []
        if self.state == "main":
            self.draw_main()
        elif self.state == "map":
            self.draw_map_dummy()
        elif self.state == "nation":
            self.draw_nation_dummy()
        elif self.state == "graphics":
            self.draw_graphics()
        elif self.state == "audio":
            self.draw_audio()
        elif self.state == "manual":
            self.draw_manual()

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL and self.state == "manual":
            self.manual_scroll -= event.y * 30
            max_scroll = max(0, getattr(self, "total_manual_height", 0) - 1)
            self.manual_scroll = max(0, min(max_scroll, self.manual_scroll))
            return

        if self.state == "audio":
            for slider in self.sliders:
                if slider.handle_event(event):
                    return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for btn in self.buttons:
                if btn.handle_click(event.pos, self.sound):
                    return

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit_app()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if self.state == "main":
                        self.quit_app()
                    else:
                        self.go("main")
                else:
                    self.handle_event(event)

                if self.result is not None:
                    running = False
                    break

            if not running:
                break

            self.draw()
            pygame.display.flip()
            self.clock.tick(30)

        return self.result
