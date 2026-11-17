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
        if self.state == "LEVEL_UP":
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

        stat_text = self.font_small.render(f"Idő: {self.elapsed_time // 1000} s | Legyőzött ellenfelek: {self.kill_count}", True, (255, 255, 255))
        screen.blit(stat_text, (self.width - stat_text.get_width() - 15, 40))

    def _rajzol_level_up(self, screen):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))

        lvl_text = self.font_large.render("Szintlépés! Válassz fejlesztést:", True, (255, 215, 0))
        screen.blit(lvl_text, (self.width // 2 - lvl_text.get_width() // 2, self.cards[0].top - 85))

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
            title = self.font_large.render("Void Swarm – Indítás: Enter", True, (255, 255, 255))
            screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2))
            help_text = self.font_small.render("WASD: mozgás | F11: teljes képernyő / ablak | Esc: kilépés", True, (210, 210, 230))
            screen.blit(help_text, (self.width // 2 - help_text.get_width() // 2, self.height // 2 + 65))

        elif self.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
            self._rajzol_hud(screen)

            if self.state == "LEVEL_UP":
                self._rajzol_level_up(screen)

            elif self.state == "GAME_OVER":
                over_text = self.font_large.render("A hajó megsemmisült – Új játék: Enter", True, (255, 50, 50))
                screen.blit(over_text, (self.width // 2 - over_text.get_width() // 2, self.height // 2 - 50))
