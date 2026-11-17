import pygame


class JatekAllapot:
    def __init__(self, szelesseg, magassag):
        self.width = szelesseg
        self.height = magassag
        self.font_large = pygame.font.SysFont(None, 64)
        self.font_mid   = pygame.font.SysFont(None, 36)
        self.font_small = pygame.font.SysFont(None, 28)
        self.font_tiny  = pygame.font.SysFont(None, 22)

        self.state = "START"
        self.paused = False
        self.ai_mod = False

        self.hp, self.max_hp = 100, 100
        self.xp, self.max_xp = 0, 100
        self.level = 1
        self.kill_count = 0
        self.xp_szorzo = 1
        self.sebzes_csokkentas = 0

        self.start_ticks = 0
        self.elapsed_time = 0
        self.pause_start_time = 0
        self.total_paused_time = 0

        self.aktualis_upgradek = []

        meretarany = min(1.5, self.height / 600)
        card_w, card_h = round(170 * meretarany), round(220 * meretarany)
        card_gap = round(15 * meretarany)
        kezdo_x = (self.width - 3 * card_w - 2 * card_gap) // 2
        self.cards = [
            pygame.Rect(kezdo_x + i * (card_w + card_gap),
                        (self.height - card_h) // 2, card_w, card_h)
            for i in range(3)
        ]

        self.btn_start = pygame.Rect(self.width // 2 - 160, self.height // 2 - 25, 320, 50)
        self.btn_ai = pygame.Rect(self.width // 2 - 160, self.height // 2 + 38, 320, 50)

        self.btn_restart = pygame.Rect(self.width // 2 - 160, self.height // 2 + 10, 320, 46)
        self.btn_restart_ai = pygame.Rect(self.width // 2 - 160, self.height // 2 + 68, 320, 46)

        self.btn_hud_ai = pygame.Rect(self.width // 2 - 85, 36, 170, 26)

    def reset(self):
        self.hp, self.max_hp = 100, 100
        self.xp, self.max_xp = 0, 100
        self.level = 1
        self.kill_count = 0
        self.xp_szorzo = 1
        self.sebzes_csokkentas = 0
        self.aktualis_upgradek = []
        self.start_ticks = pygame.time.get_ticks()
        self.total_paused_time = 0
        self.state = "PLAYING"
        self.paused = False

    def set_upgradek(self, lista):
        self.aktualis_upgradek = lista

    def add_xp(self, ertek):
        if self.state == "GAME_OVER":
            return
        self.xp += ertek * self.xp_szorzo
        if self.xp >= self.max_xp and self.state == "PLAYING":
            self.aktualis_upgradek = []
            self.state = "LEVEL_UP"
            self.paused = True
            self.pause_start_time = pygame.time.get_ticks()

    def sebzodik(self, ertek):
        valodi_sebzes = max(1, ertek - self.sebzes_csokkentas)
        self.hp -= valodi_sebzes
        if self.hp <= 0:
            self.hp = 0
            self.state = "GAME_OVER"

    def kattintas_kezeles(self, mouse_pos):
        if self.state == "START":
            if self.btn_start.collidepoint(mouse_pos):
                return "START_HUMAN"
            if self.btn_ai.collidepoint(mouse_pos):
                return "START_AI"
        elif self.state == "GAME_OVER":
            if self.btn_restart.collidepoint(mouse_pos):
                return "START_HUMAN"
            if self.btn_restart_ai.collidepoint(mouse_pos):
                return "START_AI"
        elif self.state == "PLAYING":
            if self.btn_hud_ai.collidepoint(mouse_pos):
                self.ai_mod = not self.ai_mod
                return "TOGGLE_AI"
        elif self.state == "LEVEL_UP":
            for i, card in enumerate(self.cards):
                if card.collidepoint(mouse_pos) and i < len(self.aktualis_upgradek):
                    self.xp = self.xp - self.max_xp
                    self.max_xp = int(self.max_xp * 1.2)
                    self.level += 1
                    valasztott = self.aktualis_upgradek[i]
                    self.aktualis_upgradek = []
                    self.state = "PLAYING"
                    self.paused = False
                    self.total_paused_time += pygame.time.get_ticks() - self.pause_start_time
                    if self.xp >= self.max_xp:
                        self.add_xp(0)
                    return valasztott
        return None

    def frissit_ido(self):
        if not self.paused and self.state == "PLAYING":
            self.elapsed_time = pygame.time.get_ticks() - self.start_ticks - self.total_paused_time

    def _rajzol_hud(self, screen):
        pygame.draw.rect(screen, (50, 50, 50), (10, 10, self.width - 20, 20))
        pygame.draw.rect(screen, (0, 150, 255), (10, 10, (self.width - 20) * min(1, self.xp / self.max_xp), 20))
        xp_text = self.font_small.render(f"Szint: {self.level}  XP: {self.xp}/{self.max_xp}", True, (255, 255, 255))
        screen.blit(xp_text, (20, 12))

        pygame.draw.rect(screen, (255, 0, 0), (10, 38, 280, 24))
        pygame.draw.rect(screen, (0, 255, 0), (10, 38, 280 * (self.hp / self.max_hp), 24))
        hp_text = self.font_small.render(f"Életerő: {self.hp}/{self.max_hp}", True, (255, 255, 255))
        screen.blit(hp_text, (15, 40))

<<<<<<< HEAD
        hover_ai = self.btn_hud_ai.collidepoint(pygame.mouse.get_pos())
        if self.ai_mod:
            bg_szin = (130, 40, 160) if not hover_ai else (160, 55, 195)
            border_szin = (240, 180, 255)
            szoveg = self.font_tiny.render("🤖 AI: BE (Kattints: KI)", True, (255, 255, 255))
        else:
            bg_szin = (55, 55, 75) if not hover_ai else (75, 75, 100)
            border_szin = (160, 160, 190)
            szoveg = self.font_tiny.render("🤖 AI átvétel", True, (220, 220, 240))

        pygame.draw.rect(screen, bg_szin, self.btn_hud_ai, border_radius=8)
        pygame.draw.rect(screen, border_szin, self.btn_hud_ai, 2, border_radius=8)
        screen.blit(
            szoveg,
            (self.btn_hud_ai.centerx - szoveg.get_width() // 2,
             self.btn_hud_ai.centery - szoveg.get_height() // 2)
        )

        stat_text = self.font_small.render(f"Idő: {self.elapsed_time // 1000}s | Kill: {self.kill_count}", True, (255, 255, 255))
        screen.blit(stat_text, (self.width - 220, 40))
=======
        stat_text = self.font_small.render(f"Idő: {self.elapsed_time // 1000} s | Legyőzött ellenfelek: {self.kill_count}", True, (255, 255, 255))
        screen.blit(stat_text, (self.width - stat_text.get_width() - 15, 40))
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514

    def _rajzol_level_up(self, screen):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))

        lvl_text = self.font_large.render("Szintlépés! Válassz fejlesztést:", True, (255, 215, 0))
        screen.blit(lvl_text, (self.width // 2 - lvl_text.get_width() // 2, self.cards[0].top - 85))

        if self.ai_mod:
            ai_info = self.font_small.render("[ 🤖 AI robot automatikusan választ... ]", True, (255, 220, 120))
            screen.blit(ai_info, (self.width // 2 - ai_info.get_width() // 2, self.height // 2 - 140))

        for i, card in enumerate(self.cards):
            if i >= len(self.aktualis_upgradek):
                continue

            upgrade = self.aktualis_upgradek[i]

            if upgrade.get("ritka"):
                jelzes = "RITKA · EGYSZERI" if upgrade.get("egyszeri") else "RITKA"
                ritka_text = self.font_tiny.render(jelzes, True, (255, 215, 0))
                screen.blit(ritka_text, (card.centerx - ritka_text.get_width() // 2, card.bottom - 38))

            pygame.draw.rect(screen, (45, 45, 70), card, border_radius=12)

            if upgrade.get("ritka"):
                jelzes = "RITKA · EGYSZERI" if upgrade.get("egyszeri") else "RITKA"
                ritka_text = self.font_tiny.render(jelzes, True, (255, 215, 0))
                screen.blit(ritka_text, (card.centerx - ritka_text.get_width() // 2, card.bottom - 38))

            header_rect = pygame.Rect(card.x, card.y, card.width, 55)
            pygame.draw.rect(screen, upgrade["szin"], header_rect, border_radius=12)
            pygame.draw.rect(screen, upgrade["szin"], (card.x, card.y + 25, card.width, 30))

            nev_text = self.font_mid.render(upgrade["nev"], True, (255, 255, 255))
            if nev_text.get_width() > card.width - 8:
                nev_text = self.font_small.render(upgrade["nev"], True, (255, 255, 255))
            screen.blit(nev_text, (card.x + card.width // 2 - nev_text.get_width() // 2, card.y + 13))

            for j, sor in enumerate(upgrade["leiras"]):
                sor_text = self.font_tiny.render(sor, True, (210, 210, 230))
                screen.blit(sor_text, (card.x + card.width // 2 - sor_text.get_width() // 2, card.y + 75 + j * 24))

            hover = card.collidepoint(pygame.mouse.get_pos())
            border_szin = (255, 255, 100) if hover else (160, 160, 180)
            border_sz = 3 if hover else 2
            pygame.draw.rect(screen, border_szin, card, border_sz, border_radius=12)

    def rajzol(self, screen):
        if self.state == "START":
<<<<<<< HEAD
            title = self.font_large.render("VOID SWARM - ŰRTÚLÉLŐ", True, (255, 255, 255))
            screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2 - 120))

            sub = self.font_small.render("Válassz játékmódot az indításhoz:", True, (200, 200, 220))
            screen.blit(sub, (self.width // 2 - sub.get_width() // 2, self.height // 2 - 65))

            mouse_pos = pygame.mouse.get_pos()

            hover_start = self.btn_start.collidepoint(mouse_pos)
            bg_start = (35, 85, 160) if not hover_start else (45, 110, 200)
            border_start = (120, 190, 255) if hover_start else (80, 140, 220)
            pygame.draw.rect(screen, bg_start, self.btn_start, border_radius=10)
            pygame.draw.rect(screen, border_start, self.btn_start, 3, border_radius=10)
            start_txt = self.font_mid.render("▶ Játék indítása (Ember)", True, (255, 255, 255))
            screen.blit(start_txt, (self.btn_start.centerx - start_txt.get_width() // 2, self.btn_start.centery - start_txt.get_height() // 2))

            hover_ai = self.btn_ai.collidepoint(mouse_pos)
            bg_ai = (120, 40, 150) if not hover_ai else (155, 55, 190)
            border_ai = (240, 160, 255) if hover_ai else (190, 100, 230)
            pygame.draw.rect(screen, bg_ai, self.btn_ai, border_radius=10)
            pygame.draw.rect(screen, border_ai, self.btn_ai, 3, border_radius=10)
            ai_txt = self.font_mid.render("🤖 AI Játékos indítása", True, (255, 255, 255))
            screen.blit(ai_txt, (self.btn_ai.centerx - ai_txt.get_width() // 2, self.btn_ai.centery - ai_txt.get_height() // 2))

            help_text = self.font_small.render("WASD: mozgás | F11: teljes képernyő | ENTER: ember | A: AI mód", True, (180, 180, 200))
            screen.blit(help_text, (self.width // 2 - help_text.get_width() // 2, self.height // 2 + 120))
=======
            title = self.font_large.render("Void Swarm – Indítás: Enter", True, (255, 255, 255))
            screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2))
            help_text = self.font_small.render("WASD: mozgás | F11: teljes képernyő / ablak | Esc: kilépés", True, (210, 210, 230))
            screen.blit(help_text, (self.width // 2 - help_text.get_width() // 2, self.height // 2 + 65))
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514

        elif self.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
            self._rajzol_hud(screen)

            if self.state == "LEVEL_UP":
                self._rajzol_level_up(screen)

            elif self.state == "GAME_OVER":
<<<<<<< HEAD
                over_text = self.font_large.render("HAJÓ MEGSEMMISÜLT", True, (255, 60, 60))
                screen.blit(over_text, (self.width // 2 - over_text.get_width() // 2, self.height // 2 - 95))

                stats_txt = self.font_small.render(
                    f"Szint: {self.level}  |  Killek: {self.kill_count}  |  Idő: {self.elapsed_time // 1000}s",
                    True, (220, 220, 240)
                )
                screen.blit(stats_txt, (self.width // 2 - stats_txt.get_width() // 2, self.height // 2 - 40))

                mouse_pos = pygame.mouse.get_pos()

                hover_restart = self.btn_restart.collidepoint(mouse_pos)
                bg_res = (35, 85, 160) if not hover_restart else (45, 110, 200)
                border_res = (120, 190, 255) if hover_restart else (80, 140, 220)
                pygame.draw.rect(screen, bg_res, self.btn_restart, border_radius=10)
                pygame.draw.rect(screen, border_res, self.btn_restart, 3, border_radius=10)
                res_txt = self.font_mid.render("▶ Újraindítás (Ember)", True, (255, 255, 255))
                screen.blit(res_txt, (self.btn_restart.centerx - res_txt.get_width() // 2, self.btn_restart.centery - res_txt.get_height() // 2))

                hover_res_ai = self.btn_restart_ai.collidepoint(mouse_pos)
                bg_res_ai = (120, 40, 150) if not hover_res_ai else (155, 55, 190)
                border_res_ai = (240, 160, 255) if hover_res_ai else (190, 100, 230)
                pygame.draw.rect(screen, bg_res_ai, self.btn_restart_ai, border_radius=10)
                pygame.draw.rect(screen, border_res_ai, self.btn_restart_ai, 3, border_radius=10)
                res_ai_txt = self.font_mid.render("🤖 AI Játékos újra", True, (255, 255, 255))
                screen.blit(res_ai_txt, (self.btn_restart_ai.centerx - res_ai_txt.get_width() // 2, self.btn_restart_ai.centery - res_ai_txt.get_height() // 2))

                hint = self.font_tiny.render("ENTER: új játék | A: AI játék", True, (170, 170, 190))
                screen.blit(hint, (self.width // 2 - hint.get_width() // 2, self.height // 2 + 135))
=======
                over_text = self.font_large.render("A hajó megsemmisült – Új játék: Enter", True, (255, 50, 50))
                screen.blit(over_text, (self.width // 2 - over_text.get_width() // 2, self.height // 2 - 50))
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514
