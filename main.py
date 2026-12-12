# -*- coding: utf-8 -*-
"""
Grafische Oberflaeche des Prototyps (Pygame).
Linke Seite: Kampagnenkarte mit Provinzen, Nachbarschaften und Armeen.
Rechte Seite: Infopanel zur ausgewaehlten Provinz (Stadt/Gebaeude),
              Techtree-Panel, Ereignis-Log und "Runde beenden"-Knopf.

Steuerung:
- Provinz anklicken: auswaehlen, Infos rechts anzeigen.
- "Armee bewegen": Modus aktivieren, dann Zielprovinz anklicken
  (gruen markierte Nachbarn = erlaubte Ziele).
- Gebaeude-Buttons: bauen, falls Technologie vorhanden und genug Gold.
- Technologie-Buttons: Forschung starten.
- "Runde beenden": schliesst den eigenen Zug ab, KI zieht automatisch.
"""
import sys
import pygame

from game import GameState

WIDTH, HEIGHT = 1100, 650
MAP_WIDTH = 650
PANEL_X = MAP_WIDTH + 20

BG_COLOR = (24, 28, 34)
PANEL_COLOR = (34, 38, 46)
LINE_COLOR = (90, 95, 105)
NEUTRAL_COLOR = (130, 130, 130)
TEXT_COLOR = (230, 230, 230)
MUTED_COLOR = (160, 160, 165)
HIGHLIGHT_COLOR = (80, 200, 120)
BUTTON_COLOR = (55, 65, 80)
BUTTON_HOVER = (75, 90, 110)
GOLD_COLOR = (230, 190, 90)
FOOD_COLOR = (140, 200, 120)


class Button:
    def __init__(self, rect, label, callback, enabled=True):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.callback = callback
        self.enabled = enabled

    def draw(self, surface, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos) and self.enabled
        color = BUTTON_HOVER if hovered else BUTTON_COLOR
        if not self.enabled:
            color = (45, 48, 54)
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        text_color = TEXT_COLOR if self.enabled else MUTED_COLOR
        text = font.render(self.label, True, text_color)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)

    def handle_click(self, pos):
        if self.enabled and self.rect.collidepoint(pos):
            self.callback()
            return True
        return False


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Reiche 1300-1800 - Prototyp")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", 16)
        self.font_small = pygame.font.SysFont("arial", 13)
        self.font_bold = pygame.font.SysFont("arial", 18, bold=True)
        self.font_title = pygame.font.SysFont("arial", 22, bold=True)

        self.state = GameState()
        self.selected_province_id = 0
        self.move_mode = False
        self.message = ""
        self.buttons = []

    # ---------------- Zeichnen: Karte ----------------
    def draw_map(self):
        pygame.draw.rect(self.screen, BG_COLOR, (0, 0, MAP_WIDTH, HEIGHT))
        title = self.font_title.render("Kampagnenkarte", True, TEXT_COLOR)
        self.screen.blit(title, (20, 15))

        provinces = self.state.provinces

        # Verbindungen zwischen Provinzen
        drawn_pairs = set()
        for prov in provinces.values():
            for n_id in prov.neighbors:
                pair = tuple(sorted((prov.id, n_id)))
                if pair in drawn_pairs:
                    continue
                drawn_pairs.add(pair)
                other = provinces[n_id]
                pygame.draw.line(self.screen, LINE_COLOR, prov.pos, other.pos, 2)

        valid_targets = []
        if self.move_mode:
            sel = provinces[self.selected_province_id]
            valid_targets = sel.neighbors

        for prov in provinces.values():
            x, y = prov.pos
            if prov.owner_id is None:
                color = NEUTRAL_COLOR
            else:
                color = self.state.players[prov.owner_id].color

            radius = 26
            if prov.id in valid_targets:
                pygame.draw.circle(self.screen, HIGHLIGHT_COLOR, (x, y), radius + 5, 3)

            pygame.draw.circle(self.screen, color, (x, y), radius)
            if prov.id == self.selected_province_id:
                pygame.draw.circle(self.screen, (255, 255, 255), (x, y), radius, 3)
            else:
                pygame.draw.circle(self.screen, (10, 10, 10), (x, y), radius, 1)

            name_text = self.font_small.render(prov.name, True, TEXT_COLOR)
            name_rect = name_text.get_rect(center=(x, y + radius + 12))
            self.screen.blit(name_text, name_rect)

            if prov.army:
                army_color = self.state.players[prov.army.owner_id].color
                pygame.draw.rect(
                    self.screen, (20, 20, 20),
                    (x - 10, y - 10, 20, 20), border_radius=3,
                )
                pygame.draw.rect(
                    self.screen, army_color,
                    (x - 8, y - 8, 16, 16), border_radius=3,
                )
                strength_text = self.font_small.render(str(prov.army.strength), True, (0, 0, 0))
                strength_rect = strength_text.get_rect(center=(x, y))
                self.screen.blit(strength_text, strength_rect)

        if self.move_mode:
            hint = self.font_small.render(
                "Zielprovinz anklicken (gruen markiert) - rechte Taste: abbrechen",
                True, HIGHLIGHT_COLOR,
            )
            self.screen.blit(hint, (20, HEIGHT - 25))

    # ---------------- Zeichnen: Seitenpanel ----------------
    def draw_panel(self, mouse_pos):
        pygame.draw.rect(self.screen, PANEL_COLOR, (MAP_WIDTH, 0, WIDTH - MAP_WIDTH, HEIGHT))
        self.buttons = []
        y = 15

        player = self.state.current_player()
        era_index = self._current_era_index(player)

        header = self.font_title.render(
            "Runde {} - {}".format(self.state.turn_number, player.name), True, TEXT_COLOR,
        )
        self.screen.blit(header, (PANEL_X, y))
        y += 28

        era_text = self.font_small.render(
            "Zeitalter: {}".format(self.state.eras[era_index]), True, MUTED_COLOR,
        )
        self.screen.blit(era_text, (PANEL_X, y))
        y += 22

        res_text = self.font.render(
            "Gold: {}    Nahrung: {}".format(player.gold, player.food), True, GOLD_COLOR,
        )
        self.screen.blit(res_text, (PANEL_X, y))
        y += 30

        if self.state.game_over is not None:
            winner = self.state.players[self.state.game_over].name
            over_text = self.font_bold.render("Spiel vorbei - {} gewinnt!".format(winner), True, HIGHLIGHT_COLOR)
            self.screen.blit(over_text, (PANEL_X, y))
            y += 30

        y = self.draw_province_section(y, player)
        y += 10
        y = self.draw_research_section(y, player)
        y += 10
        y = self.draw_log_section(y)

        # "Runde beenden"-Knopf unten
        end_rect = (PANEL_X, HEIGHT - 55, WIDTH - PANEL_X - 20, 36)
        end_enabled = player.is_human and self.state.game_over is None
        end_btn = Button(end_rect, "Runde beenden", self.end_turn, enabled=end_enabled)
        end_btn.draw(self.screen, self.font_bold, mouse_pos)
        self.buttons.append(end_btn)

    def _current_era_index(self, player):
        era = 0
        for tid in player.researched:
            era = max(era, self.state.tech_defs[tid]["era"])
        return era

    def draw_province_section(self, y, player):
        prov = self.state.provinces[self.selected_province_id]
        title = self.font_bold.render("Provinz: {}".format(prov.name), True, TEXT_COLOR)
        self.screen.blit(title, (PANEL_X, y))
        y += 24

        owner_name = "neutral" if prov.owner_id is None else self.state.players[prov.owner_id].name
        info = self.font_small.render(
            "Besitzer: {}    Bevoelkerung: {}".format(owner_name, prov.city.population),
            True, MUTED_COLOR,
        )
        self.screen.blit(info, (PANEL_X, y))
        y += 20

        income = self.font_small.render(
            "Einkommen/Runde - Gold: {}  Nahrung: {}  Forschung: {}".format(
                prov.city.gold_income(self.state.building_defs),
                prov.city.food_income(self.state.building_defs),
                prov.city.research_income(self.state.building_defs),
            ),
            True, FOOD_COLOR,
        )
        self.screen.blit(income, (PANEL_X, y))
        y += 22

        buildings_label = "Gebaeude: " + (
            ", ".join(self.state.building_defs[b].name for b in prov.city.buildings)
            if prov.city.buildings else "keine"
        )
        b_text = self.font_small.render(buildings_label, True, MUTED_COLOR)
        self.screen.blit(b_text, (PANEL_X, y))
        y += 22

        # Armee-Aktion
        if prov.army and prov.army.owner_id == player.id and prov.owner_id == player.id:
            can_move = prov.army.moves_left > 0 and self.state.game_over is None
            label = "Armee bewegen" if not self.move_mode else "Bewegung aktiv (rechte Taste = abbrechen)"
            btn = Button((PANEL_X, y, 200, 28), label, self.toggle_move_mode, enabled=can_move or self.move_mode)
            btn.draw(self.screen, self.font_small, pygame.mouse.get_pos())
            self.buttons.append(btn)
            y += 34

        # Baumenue, nur fuer eigene Provinzen
        if prov.owner_id == player.id and player.is_human:
            buildable = self.state.buildable_in(player, prov)
            if buildable:
                label = self.font_small.render("Verfuegbare Gebaeude:", True, TEXT_COLOR)
                self.screen.blit(label, (PANEL_X, y))
                y += 18
                for bid in buildable:
                    bdef = self.state.building_defs[bid]
                    btn_label = "{} bauen ({} Gold)".format(bdef.name, bdef.cost)
                    enabled = player.gold >= bdef.cost
                    btn = Button(
                        (PANEL_X, y, 260, 24), btn_label,
                        lambda b=bid, p=prov: self.do_build(p, b), enabled=enabled,
                    )
                    btn.draw(self.screen, self.font_small, pygame.mouse.get_pos())
                    self.buttons.append(btn)
                    y += 27
        return y

    def draw_research_section(self, y, player):
        title = self.font_bold.render("Technologiebaum", True, TEXT_COLOR)
        self.screen.blit(title, (PANEL_X, y))
        y += 22

        if player.current_research:
            tech = self.state.tech_defs[player.current_research]
            progress = "{}/{}".format(player.research_points, tech["cost"])
            cur_text = self.font_small.render(
                "Erforscht gerade: {} ({})".format(tech["name"], progress), True, FOOD_COLOR,
            )
            self.screen.blit(cur_text, (PANEL_X, y))
            y += 20
        elif player.is_human:
            options = self.state.available_techs(player)
            if options:
                label = self.font_small.render("Verfuegbare Technologien:", True, TEXT_COLOR)
                self.screen.blit(label, (PANEL_X, y))
                y += 18
                for tid in options:
                    tdef = self.state.tech_defs[tid]
                    btn_label = "{} ({} Fp, {})".format(
                        tdef["name"], tdef["cost"], self.state.eras[tdef["era"]].split(" ")[0],
                    )
                    btn = Button(
                        (PANEL_X, y, 300, 24), btn_label,
                        lambda t=tid: self.do_research(t),
                    )
                    btn.draw(self.screen, self.font_small, pygame.mouse.get_pos())
                    self.buttons.append(btn)
                    y += 27
            else:
                done_text = self.font_small.render("Alle verfuegbaren Technologien erforscht.", True, MUTED_COLOR)
                self.screen.blit(done_text, (PANEL_X, y))
                y += 20

        researched_names = [self.state.tech_defs[t]["name"] for t in player.researched]
        researched_label = "Erforscht: " + (", ".join(researched_names) if researched_names else "-")
        r_text = self.font_small.render(researched_label, True, MUTED_COLOR)
        self.screen.blit(r_text, (PANEL_X, y))
        y += 22
        return y

    def draw_log_section(self, y):
        title = self.font_bold.render("Ereignisse", True, TEXT_COLOR)
        self.screen.blit(title, (PANEL_X, y))
        y += 20
        for line in self.state.log[-5:]:
            text = self.font_small.render(line, True, MUTED_COLOR)
            self.screen.blit(text, (PANEL_X, y))
            y += 18
        return y

    # ---------------- Aktionen ----------------
    def toggle_move_mode(self):
        self.move_mode = not self.move_mode

    def do_build(self, province, building_id):
        player = self.state.current_player()
        ok, msg = self.state.build_building(player, province, building_id)
        self.message = msg

    def do_research(self, tech_id):
        player = self.state.current_player()
        ok, msg = self.state.start_research(player, tech_id)
        self.message = msg

    def end_turn(self):
        self.state.end_turn()
        self.move_mode = False
        if self.state.current_player().is_human:
            own = self.state.player_provinces(self.state.current_player().id)
            if own:
                self.selected_province_id = own[0].id

    def handle_map_click(self, pos):
        for prov in self.state.provinces.values():
            x, y = prov.pos
            if (x - pos[0]) ** 2 + (y - pos[1]) ** 2 <= 26 ** 2:
                player = self.state.current_player()
                if self.move_mode:
                    sel_prov = self.state.provinces[self.selected_province_id]
                    if prov.id in sel_prov.neighbors and sel_prov.army:
                        ok, msg = self.state.move_army(player, sel_prov.army, prov.id)
                        self.message = msg
                        self.move_mode = False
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
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 3:  # rechte Maustaste bricht Bewegen ab
                        self.move_mode = False
                    elif event.button == 1:
                        clicked_button = False
                        for btn in self.buttons:
                            if btn.handle_click(event.pos):
                                clicked_button = True
                                break
                        if not clicked_button and event.pos[0] < MAP_WIDTH:
                            self.handle_map_click(event.pos)

            self.screen.fill(BG_COLOR)
            self.draw_map()
            self.draw_panel(mouse_pos)
            pygame.display.flip()
            self.clock.tick(30)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
