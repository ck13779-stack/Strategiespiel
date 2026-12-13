# -*- coding: utf-8 -*-
"""
Grafische Oberflaeche des Prototyps (Pygame), Vollbild 1920x1080.

Die Weltkarte (echte Provinzflaechen, kein Punktraster) liegt als
Pergament auf einem Kartentisch. Schwebende Bedienelemente auf dem
Tisch:
- Taschenuhr oben links (reale Uhrzeit + Spieljahr).
- Kleines Pergament oben rechts: Daten der ausgewaehlten Provinz.
- Folianten darunter: geschlossen ein Symbol, per Klick aufgeklappt
  zeigt er den Technologiebaum und die aktuelle Forschung.
- "Runde beenden" unten rechts, letzte Ereignisse unten links.

Steuerung:
- Provinz anklicken: auswaehlen (Pergament oben rechts aktualisiert sich).
- "Armee bewegen" (im Pergament): Zielprovinz anklicken (gruen markierte
  Nachbarn; Meeresfelder gehen ohne Flotte noch nicht).
- Gebaeude-/Technologie-Knoepfe: im Pergament bzw. im aufgeklappten
  Folianten.
- Esc: Spiel beenden (wichtig im Vollbildmodus ohne Fensterrahmen).
"""
import sys
import pygame

from game import GameState
from game_data import WORLD_W, WORLD_H, SEA_COLOR
import theme
from theme import PocketWatch

WIDTH, HEIGHT = 1920, 1080

MAP_MARGIN = 30
MAP_MARGIN_TOP = 150
MAP_MARGIN_BOTTOM = 30

WATCH_CENTER = (82, 88)
WATCH_RADIUS = 42

CARD_RECT = pygame.Rect(WIDTH - 20 - 380, 20, 380, 300)
TOME_CLOSED_RECT = pygame.Rect(CARD_RECT.right - 120, CARD_RECT.bottom + 15, 120, 42)
TOME_OPEN_RECT = pygame.Rect(0, 0, 920, 760)
TOME_OPEN_RECT.center = (WIDTH // 2, HEIGHT // 2)

END_TURN_RECT = pygame.Rect(WIDTH - 20 - 240, HEIGHT - 20 - 56, 240, 56)
NEWSPAPER_RECT = pygame.Rect(0, 0, 760, 150)
NEWSPAPER_RECT.midbottom = (WIDTH // 2 - 160, HEIGHT - 12)

# Zoom: min = ganze Welt sichtbar, max = ungefaehr 3x3 Provinzen.
ZOOM_STEP = 1.15

BG_COLOR = theme.WOOD_BASE
LINE_COLOR = (90, 70, 46)
BORDER_LAND = (58, 42, 26)
BORDER_SEA = (24, 46, 72)
TEXT_COLOR = (236, 228, 210)
MUTED_COLOR = (190, 175, 150)
HIGHLIGHT_COLOR = (90, 190, 110)
BUTTON_COLOR = (178, 150, 100)
BUTTON_HOVER = (205, 176, 118)
GOLD_COLOR = (150, 108, 30)
FOOD_COLOR = (54, 110, 46)
INK = theme.WATCH_INK


class Button:
    def __init__(self, rect, label, callback, enabled=True, ink=True):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.callback = callback
        self.enabled = enabled
        self.ink = ink  # Textfarbe: dunkle Tinte (auf Pergament) oder hell

    def draw(self, surface, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos) and self.enabled
        color = BUTTON_HOVER if hovered else BUTTON_COLOR
        if not self.enabled:
            color = (150, 140, 120)
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        pygame.draw.rect(surface, INK, self.rect, 1, border_radius=4)
        text_color = INK if self.enabled else (110, 100, 90)
        text = font.render(self.label, True, text_color)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)

    def handle_click(self, pos):
        if self.enabled and self.rect.collidepoint(pos):
            self.callback()
            return True
        return False


def point_in_polygon(point, polygon):
    """Einfacher Ray-Casting-Test, ob ein Punkt innerhalb eines
    (konvexen oder leicht konkaven) Vielecks liegt."""
    x, y = point
    inside = False
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            x_at_y = x1 + (y - y1) * (x2 - x1) / (y2 - y1) if y2 != y1 else x1
            if x < x_at_y:
                inside = not inside
    return inside


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Reiche 1300-1800 - Prototyp")
        try:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
        except pygame.error:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("georgia,garamond,arial", 18)
        self.font_small = pygame.font.SysFont("georgia,garamond,arial", 14)
        self.font_bold = pygame.font.SysFont("georgia,garamond,arial", 20, bold=True)
        self.font_title = pygame.font.SysFont("georgia,garamond,arial", 26, bold=True)
        self.font_tiny = pygame.font.SysFont("georgia,garamond,arial", 12)

        self.state = GameState()
        own = self.state.player_provinces(0)
        self.selected_province_id = own[0].id if own else 0
        self.move_mode = False
        self.tome_open = False
        self.buttons = []

        avail_w = WIDTH - 2 * MAP_MARGIN
        avail_h = HEIGHT - MAP_MARGIN_TOP - MAP_MARGIN_BOTTOM

        self.wood_texture = theme.generate_wood_texture(WIDTH, HEIGHT, seed=11)
        self.parchment_rect = pygame.Rect(
            MAP_MARGIN - 15, MAP_MARGIN_TOP - 15, avail_w + 30, avail_h + 30,
        )
        self.parchment_texture = theme.generate_parchment_texture(
            self.parchment_rect.width, self.parchment_rect.height, seed=12,
        )
        self.card_texture = theme.generate_parchment_texture(
            CARD_RECT.width, CARD_RECT.height, seed=13,
        )
        self.newspaper_texture = theme.generate_newspaper_texture(
            NEWSPAPER_RECT.width, NEWSPAPER_RECT.height, seed=14,
        )
        self.watch = PocketWatch(WATCH_CENTER, WATCH_RADIUS)

        # --- Kamera: Mittelpunkt in Weltkoordinaten + Zoomstufe ---
        # view_w/view_h sind der eigentliche "Sichtbereich" innerhalb des
        # Pergaments (etwas kleiner als das Pergament selbst, wegen des
        # gemalten Randes).
        self.view_w = self.parchment_rect.width - 30
        self.view_h = self.parchment_rect.height - 30
        self.view_center_screen = self.parchment_rect.center

        self.min_scale = min(self.view_w / WORLD_W, self.view_h / WORLD_H)
        cell_w = WORLD_W / 25.0  # entspricht GRID_COLS, siehe game_data
        cell_h = WORLD_H / 12.0  # entspricht GRID_ROWS
        cell = min(cell_w, cell_h)
        self.max_scale = min(self.view_w, self.view_h) / (3 * cell)
        if self.max_scale < self.min_scale:
            self.max_scale = self.min_scale

        self.scale = self.min_scale
        self.cam_center = [WORLD_W / 2.0, WORLD_H / 2.0]

        self.dragging = False
        self.drag_moved = False
        self.drag_last_pos = None

    def to_screen(self, pos):
        x, y = pos
        cx, cy = self.view_center_screen
        return (
            cx + (x - self.cam_center[0]) * self.scale,
            cy + (y - self.cam_center[1]) * self.scale,
        )

    def to_world(self, pos):
        x, y = pos
        cx, cy = self.view_center_screen
        return (
            self.cam_center[0] + (x - cx) / self.scale,
            self.cam_center[1] + (y - cy) / self.scale,
        )

    def clamp_camera(self):
        half_w = (self.view_w / 2.0) / self.scale
        half_h = (self.view_h / 2.0) / self.scale

        if half_w * 2 >= WORLD_W:
            self.cam_center[0] = WORLD_W / 2.0
        else:
            self.cam_center[0] = max(half_w, min(WORLD_W - half_w, self.cam_center[0]))

        if half_h * 2 >= WORLD_H:
            self.cam_center[1] = WORLD_H / 2.0
        else:
            self.cam_center[1] = max(half_h, min(WORLD_H - half_h, self.cam_center[1]))

    def zoom_at(self, screen_pos, steps):
        """Zoomt um den Faktor ZOOM_STEP^steps, so dass der Weltpunkt
        unter dem Mauszeiger an derselben Bildschirmstelle bleibt
        (Zoom-zum-Cursor), begrenzt auf [min_scale, max_scale]."""
        if steps == 0:
            return
        world_before = self.to_world(screen_pos)
        new_scale = self.scale * (ZOOM_STEP ** steps)
        new_scale = max(self.min_scale, min(self.max_scale, new_scale))
        if new_scale == self.scale:
            return
        self.scale = new_scale
        cx, cy = self.view_center_screen
        self.cam_center[0] = world_before[0] - (screen_pos[0] - cx) / self.scale
        self.cam_center[1] = world_before[1] - (screen_pos[1] - cy) / self.scale
        self.clamp_camera()

    def pan_by_screen_delta(self, dx, dy):
        self.cam_center[0] -= dx / self.scale
        self.cam_center[1] -= dy / self.scale
        self.clamp_camera()

    def get_screen_polygon(self, prov):
        return [self.to_screen(pt) for pt in prov.polygon]

    # ---------------- Zeichnen: Karte ----------------
    def draw_map(self):
        self.screen.blit(self.parchment_texture, self.parchment_rect)

        title = self.font_title.render("Weltkarte", True, TEXT_COLOR)
        title_rect = title.get_rect(midtop=(WIDTH // 2, 16))
        self.screen.blit(title, title_rect)

        provinces = self.state.provinces
        valid_targets = []
        if self.move_mode:
            sel = provinces[self.selected_province_id]
            valid_targets = sel.neighbors

        # Beim Zoomen/Verschieben sollen die Provinzflaechen nie ueber
        # den Pergamentrand hinaus gezeichnet werden.
        clip_rect = self.parchment_rect.inflate(-10, -10)
        self.screen.set_clip(clip_rect)

        for prov in provinces.values():
            poly = self.get_screen_polygon(prov)

            if prov.is_sea:
                fill_color = SEA_COLOR
                border = BORDER_SEA
            else:
                fill_color = prov.city.climate_def["color"]
                border = BORDER_LAND

            if prov.owner_id is not None:
                owner_color = self.state.players[prov.owner_id].color
                fill_color = tuple((c + o) // 2 for c, o in zip(fill_color, owner_color))

            pygame.draw.polygon(self.screen, fill_color, poly)
            pygame.draw.polygon(self.screen, border, poly, 1)

            if prov.id in valid_targets:
                pygame.draw.polygon(self.screen, HIGHLIGHT_COLOR, poly, 3)
            if prov.id == self.selected_province_id:
                pygame.draw.polygon(self.screen, (255, 255, 255), poly, 3)

            if prov.army:
                cx, cy = self.to_screen(prov.pos)
                army_color = self.state.players[prov.army.owner_id].color
                pygame.draw.circle(self.screen, (15, 15, 15), (cx, cy), 7)
                pygame.draw.circle(self.screen, army_color, (cx, cy), 5)

        self.screen.set_clip(None)

        hint_color = (110, 30, 20) if self.move_mode else theme.PARCHMENT_EDGE
        hint_label = (
            "Zielprovinz anklicken - rechte Maustaste bricht ab"
            if self.move_mode else
            "Mausrad: zoomen - Ziehen: verschieben - Farbe = Klimazone/Besitzer"
        )
        hint = self.font_small.render(hint_label, True, hint_color)
        self.screen.blit(hint, (self.parchment_rect.x + 10, self.parchment_rect.bottom - 24))

    # ---------------- Zeichnen: Taschenuhr ----------------
    def draw_watch(self):
        self.watch.draw(self.screen, self.font_small, self.state.current_year())

    # ---------------- Zeichnen: Pergament mit Provinzdaten ----------------
    def draw_province_card(self):
        self.screen.blit(self.card_texture, CARD_RECT)
        player = self.state.current_player()
        x = CARD_RECT.x + 16
        y = CARD_RECT.y + 12
        right = CARD_RECT.right - 16

        status = self.font_small.render(
            "Jahr {} - Runde {}/{} - {}".format(
                self.state.current_year(), self.state.turn_number,
                self.state.max_turns, player.name,
            ),
            True, INK,
        )
        self.screen.blit(status, (x, y))
        y += 18

        res = self.font_small.render(
            "Gold: {}    Nahrung: {}".format(player.gold, player.food), True, GOLD_COLOR,
        )
        self.screen.blit(res, (x, y))
        y += 22

        if self.state.game_over is not None:
            if self.state.game_over == "unentschieden":
                over_label = "Spielende: Unentschieden"
            else:
                winner = self.state.players[self.state.game_over].name
                over_label = "Spielende: {} siegt!".format(winner)
            over_text = self.font_small.render(over_label, True, (140, 20, 20))
            self.screen.blit(over_text, (x, y))
            y += 20

        pygame.draw.line(self.screen, theme.PARCHMENT_EDGE, (x, y), (right, y), 1)
        y += 8

        prov = self.state.provinces[self.selected_province_id]
        title = self.font_bold.render(prov.name, True, INK)
        self.screen.blit(title, (x, y))
        y += 24

        if prov.is_sea:
            info = self.font_small.render("Meeresfeld - ohne Flotte nicht befahrbar.", True, INK)
            self.screen.blit(info, (x, y))
            return

        owner_name = "neutral" if prov.owner_id is None else self.state.players[prov.owner_id].name
        info = self.font_small.render(
            "{}  -  {}".format(owner_name, prov.city.climate_def["name"]), True, INK,
        )
        self.screen.blit(info, (x, y))
        y += 18

        villages = ", ".join(v.name for v in prov.city.villages)
        vtext = self.font_tiny.render(
            "Doerfer ({}): {}".format(len(prov.city.villages), villages), True, INK,
        )
        self.screen.blit(vtext, (x, y))
        y += 18

        income = self.font_tiny.render(
            "Ertrag/Runde - Gold {}  Nahrung {}  Forschung {}".format(
                prov.city.gold_income(self.state.building_defs),
                prov.city.food_income(self.state.building_defs),
                prov.city.research_income(self.state.building_defs),
            ),
            True, FOOD_COLOR,
        )
        self.screen.blit(income, (x, y))
        y += 20

        buildings_label = "Gebaeude: " + (
            ", ".join(self.state.building_defs[b].name for b in prov.city.buildings)
            if prov.city.buildings else "keine"
        )
        b_text = self.font_tiny.render(buildings_label, True, INK)
        self.screen.blit(b_text, (x, y))
        y += 22

        if prov.army and prov.army.owner_id == player.id and prov.owner_id == player.id:
            can_move = prov.army.moves_left > 0 and self.state.game_over is None
            label = "Armee bewegen (Staerke {})".format(prov.army.strength)
            if self.move_mode:
                label = "Bewegung aktiv (Abbruch: rechte Maustaste)"
            btn = Button(
                (x, y, right - x, 26), label, self.toggle_move_mode,
                enabled=can_move or self.move_mode,
            )
            btn.draw(self.screen, self.font_tiny, pygame.mouse.get_pos())
            self.buttons.append(btn)
            y += 30

        if prov.owner_id == player.id and player.is_human:
            buildable = self.state.buildable_in(player, prov)
            for bid in buildable:
                if y > CARD_RECT.bottom - 28:
                    break
                bdef = self.state.building_defs[bid]
                label = "{} bauen ({} Gold)".format(bdef.name, bdef.cost)
                enabled = player.gold >= bdef.cost
                btn = Button(
                    (x, y, right - x, 24), label,
                    lambda b=bid, p=prov: self.do_build(p, b), enabled=enabled,
                )
                btn.draw(self.screen, self.font_tiny, pygame.mouse.get_pos())
                self.buttons.append(btn)
                y += 27

    # ---------------- Zeichnen: Folianten ----------------
    def draw_tome(self):
        if not self.tome_open:
            theme.draw_closed_tome(self.screen, TOME_CLOSED_RECT, self.font_tiny, "Forschung")
            btn = Button(TOME_CLOSED_RECT, "", self.toggle_tome)
            self.buttons.append(btn)
            return

        theme.draw_open_tome_background(self.screen, TOME_OPEN_RECT)
        x = TOME_OPEN_RECT.x + 30
        y = TOME_OPEN_RECT.y + 24
        right = TOME_OPEN_RECT.right - 30

        title = self.font_title.render("Technologiebaum", True, INK)
        self.screen.blit(title, (x, y))

        close_rect = pygame.Rect(TOME_OPEN_RECT.right - 44, TOME_OPEN_RECT.y + 14, 28, 28)
        close_btn = Button(close_rect, "X", self.toggle_tome)
        close_btn.draw(self.screen, self.font_small, pygame.mouse.get_pos())
        self.buttons.append(close_btn)
        y += 40

        player = self.state.current_player()

        for era_index, era_name in enumerate(self.state.eras):
            era_text = self.font_bold.render(era_name, True, theme.BRASS_DARK)
            self.screen.blit(era_text, (x, y))
            y += 26
            for tid, tdef in self.state.tech_defs.items():
                if tdef["era"] != era_index:
                    continue
                status = ""
                if tid in player.researched:
                    status = " (erforscht)"
                elif tid == player.current_research:
                    status = " (laeuft: {}/{})".format(player.research_points, tdef["cost"])

                line = "{}{}  -  Kosten {} Fp".format(tdef["name"], status, tdef["cost"])
                can_start = (
                    player.is_human and player.current_research is None
                    and tid not in player.researched
                    and player.can_research(tid, self.state.tech_defs)
                )
                if can_start:
                    btn = Button(
                        (x, y, right - x, 24), line + "  [erforschen]",
                        lambda t=tid: self.do_research(t),
                    )
                    btn.draw(self.screen, self.font_tiny, pygame.mouse.get_pos())
                    self.buttons.append(btn)
                else:
                    color = FOOD_COLOR if tid in player.researched else INK
                    text = self.font_tiny.render(line, True, color)
                    self.screen.blit(text, (x, y))
                y += 25
            y += 10

        # Rechte Buchseite: Details zur aktuell gewaehlten Forschung.
        right_x = TOME_OPEN_RECT.centerx + 30
        right_y = TOME_OPEN_RECT.y + 24
        right_w = TOME_OPEN_RECT.right - 30 - right_x

        heading = self.font_bold.render("Aktuelle Forschungsaufgabe", True, INK)
        self.screen.blit(heading, (right_x, right_y))
        right_y += 36

        if player.current_research:
            tdef = self.state.tech_defs[player.current_research]
            name_text = self.font_title.render(tdef["name"], True, theme.BRASS_DARK)
            self.screen.blit(name_text, (right_x, right_y))
            right_y += 34

            era_text = self.font_small.render(
                "Zeitalter: {}".format(self.state.eras[tdef["era"]]), True, INK,
            )
            self.screen.blit(era_text, (right_x, right_y))
            right_y += 24

            progress = min(1.0, player.research_points / tdef["cost"])
            bar_rect = pygame.Rect(right_x, right_y, right_w, 18)
            pygame.draw.rect(self.screen, (200, 188, 158), bar_rect, border_radius=4)
            fill_rect = pygame.Rect(right_x, right_y, int(right_w * progress), 18)
            pygame.draw.rect(self.screen, FOOD_COLOR, fill_rect, border_radius=4)
            pygame.draw.rect(self.screen, INK, bar_rect, 1, border_radius=4)
            progress_text = self.font_tiny.render(
                "{} / {} Forschungspunkte".format(player.research_points, tdef["cost"]),
                True, INK,
            )
            self.screen.blit(progress_text, progress_text.get_rect(midleft=(right_x, right_y + 30)))
            right_y += 56

            unlock_id = tdef.get("unlocks_building")
            if unlock_id:
                bdef = self.state.building_defs[unlock_id]
                unlock_text = self.font_small.render(
                    "Schaltet frei: {} (+{} Gold / +{} Nahrung / +{} Forschung je Stadt)".format(
                        bdef.name, bdef.gold_bonus, bdef.food_bonus, bdef.research_bonus,
                    ),
                    True, INK,
                )
            else:
                unlock_text = self.font_small.render(
                    "Schaltet keine neuen Gebaeude frei (Voraussetzung fuer Folgetechnologien).",
                    True, INK,
                )
            self.screen.blit(unlock_text, (right_x, right_y))
            right_y += 26

            prereqs = tdef["prereqs"]
            if prereqs:
                prereq_names = ", ".join(self.state.tech_defs[p]["name"] for p in prereqs)
                prereq_text = self.font_tiny.render("Voraussetzung: {}".format(prereq_names), True, MUTED_COLOR)
                self.screen.blit(prereq_text, (right_x, right_y))
        else:
            info_text = self.font_small.render(
                "Keine Forschung aktiv - waehle links eine Technologie aus.", True, theme.PARCHMENT_EDGE,
            )
            self.screen.blit(info_text, (right_x, right_y))

    def _point_in_open_tome(self, pos):
        return self.tome_open and TOME_OPEN_RECT.collidepoint(pos)

    # ---------------- Zeichnen: Rundenknopf & Ereignisse ----------------
    def draw_end_turn(self):
        player = self.state.current_player()
        enabled = player.is_human and self.state.game_over is None
        btn = Button(END_TURN_RECT, "Runde beenden", self.end_turn, enabled=enabled)
        btn.draw(self.screen, self.font_bold, pygame.mouse.get_pos())
        self.buttons.append(btn)

    def draw_log(self):
        """Ereignis-Log als gefaltete Zeitung am unteren Rand des Tisches:
        Kopfzeile ueber beide Spalten, Meldungen darunter linke/rechte
        Spalte, mit einer Faltung in der Mitte."""
        self.screen.blit(self.newspaper_texture, NEWSPAPER_RECT)

        masthead = self.font_bold.render("Der Reichsbote", True, theme.NEWSPAPER_INK)
        masthead_rect = masthead.get_rect(midtop=(NEWSPAPER_RECT.centerx, NEWSPAPER_RECT.y + 8))
        self.screen.blit(masthead, masthead_rect)

        sub = self.font_tiny.render(
            "Jahr {} - Chronik der Ereignisse".format(self.state.current_year()),
            True, theme.NEWSPAPER_INK,
        )
        sub_rect = sub.get_rect(midtop=(NEWSPAPER_RECT.centerx, masthead_rect.bottom + 2))
        self.screen.blit(sub, sub_rect)

        rule_y = sub_rect.bottom + 4
        pygame.draw.line(
            self.screen, theme.NEWSPAPER_INK,
            (NEWSPAPER_RECT.x + 10, rule_y), (NEWSPAPER_RECT.right - 10, rule_y), 1,
        )

        entries = self.state.log[-4:]
        mid = (len(entries) + 1) // 2
        columns = [entries[:mid], entries[mid:]]
        col_width = NEWSPAPER_RECT.width // 2 - 20

        for col_index, col_entries in enumerate(columns):
            col_x = NEWSPAPER_RECT.x + 14 + col_index * (NEWSPAPER_RECT.width // 2)
            y = rule_y + 8
            for line in col_entries:
                for wrapped in self._wrap_text(line, self.font_tiny, col_width):
                    text = self.font_tiny.render(wrapped, True, theme.NEWSPAPER_INK)
                    self.screen.blit(text, (col_x, y))
                    y += 15
                y += 4

    @staticmethod
    def _wrap_text(text, font, max_width):
        words = text.split(" ")
        lines = []
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if font.size(trial)[0] <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    # ---------------- Aktionen ----------------
    def toggle_move_mode(self):
        self.move_mode = not self.move_mode

    def toggle_tome(self):
        self.tome_open = not self.tome_open
        self.move_mode = False

    def do_build(self, province, building_id):
        player = self.state.current_player()
        self.state.build_building(player, province, building_id)

    def do_research(self, tech_id):
        player = self.state.current_player()
        self.state.start_research(player, tech_id)

    def end_turn(self):
        self.state.end_turn()
        self.move_mode = False
        if self.state.current_player().is_human:
            own = self.state.player_provinces(self.state.current_player().id)
            if own:
                self.selected_province_id = own[0].id

    def handle_map_click(self, pos):
        if not self.parchment_rect.collidepoint(pos):
            return
        for prov in self.state.provinces.values():
            if point_in_polygon(pos, self.get_screen_polygon(prov)):
                player = self.state.current_player()
                if self.move_mode:
                    sel_prov = self.state.provinces[self.selected_province_id]
                    if prov.id in sel_prov.neighbors and sel_prov.army:
                        ok, _ = self.state.move_army(player, sel_prov.army, prov.id)
                        self.move_mode = False
                        if ok:
                            self.selected_province_id = prov.id
                else:
                    self.selected_province_id = prov.id
                return

    # ---------------- Hauptschleife ----------------
    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                elif event.type == pygame.MOUSEWHEEL:
                    self.zoom_at(mouse_pos, event.y)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 3:
                        self.move_mode = False
                    elif event.button == 1:
                        clicked_button = False
                        for btn in self.buttons:
                            if btn.handle_click(event.pos):
                                clicked_button = True
                                break
                        if not clicked_button and not self.tome_open:
                            # Erst merken - ob es ein Klick (Auswahl) oder
                            # ein Ziehen (Kartenverschieben) wird, zeigt
                            # sich erst bei der naechsten Mausbewegung.
                            self.dragging = True
                            self.drag_moved = False
                            self.drag_last_pos = event.pos
                        elif not clicked_button and self.tome_open:
                            if not self._point_in_open_tome(event.pos):
                                self.tome_open = False
                elif event.type == pygame.MOUSEMOTION:
                    if self.dragging and self.drag_last_pos is not None:
                        dx = event.pos[0] - self.drag_last_pos[0]
                        dy = event.pos[1] - self.drag_last_pos[1]
                        if self.drag_moved or dx * dx + dy * dy > 16:
                            self.drag_moved = True
                            self.pan_by_screen_delta(dx, dy)
                            self.drag_last_pos = event.pos
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1 and self.dragging:
                        if not self.drag_moved:
                            self.handle_map_click(event.pos)
                        self.dragging = False
                        self.drag_moved = False
                        self.drag_last_pos = None

            self.buttons = []
            self.screen.blit(self.wood_texture, (0, 0))
            self.draw_map()
            self.draw_watch()
            self.draw_province_card()
            self.draw_end_turn()
            self.draw_log()
            self.draw_tome()  # zuletzt, damit der aufgeklappte Foliant obenauf liegt
            pygame.display.flip()
            self.clock.tick(30)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
