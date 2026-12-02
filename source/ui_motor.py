import pygame
from jatek_beallitasok import JATEKIDO_MP


class JatekAllapot:
    def __init__(self, szelesseg, magassag):
        self.state = "START"
        self.paused = False
        self.ai_mod = False
        self.ai_elerheto = True

        self.hp, self.max_hp = 100, 100
        self.xp, self.max_xp = 0, 100
        self.level = 1
        self.kill_count = 0
        self.xp_szorzo = 1
        self.sebzes_csokkentes = 0

        self.start_ticks = 0
        self.elapsed_time = 0
        self.pause_start_time = 0
        self.total_paused_time = 0

        self.aktualis_upgradek = []
        self.atmeretezes(szelesseg, magassag)

    def atmeretezes(self, szelesseg, magassag):
        """A kezelőfelület elemeinek és betűméreteinek igazítása az aktuális ablakmérethez."""
        self.width = szelesseg
        self.height = magassag
        s = max(0.65, min(2.0, min(szelesseg / 1280, magassag / 720)))
        self.skala = s

        self.font_large = pygame.font.SysFont(None, max(32, round(52 * s)))
        self.font_mid   = pygame.font.SysFont(None, max(22, round(30 * s)))
        self.font_small = pygame.font.SysFont(None, max(18, round(24 * s)))
        self.font_tiny  = pygame.font.SysFont(None, max(15, round(19 * s)))

        self._overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._overlay.fill((0, 0, 0, 185))

        margin = max(6, round(10 * s))
        self._hud_margin = margin
        xp_h = max(18, round(22 * s))
        self._hud_xp_rect = pygame.Rect(margin, margin, self.width - 2 * margin, xp_h)

        row_y = margin + xp_h + max(6, round(8 * s))
        hp_w = min(round(260 * s), self.width // 3 - margin)
        hp_h = max(20, round(24 * s))
        self._hud_hp_rect = pygame.Rect(margin, row_y, hp_w, hp_h)

        ai_w = max(145, round(185 * s))
        ai_h = max(24, round(28 * s))
        self.btn_hud_ai = pygame.Rect(
            self.width // 2 - ai_w // 2,
            row_y + (hp_h - ai_h) // 2,
            ai_w,
            ai_h,
        )

        card_w = round(235 * s)
        card_h = round(285 * s)
        card_gap = round(24 * s)
        kezdo_x = (self.width - 3 * card_w - 2 * card_gap) // 2
        card_top = (self.height - card_h) // 2 + round(25 * s)
        self.cards = [
            pygame.Rect(kezdo_x + i * (card_w + card_gap), card_top, card_w, card_h)
            for i in range(3)
        ]

        cx, cy = self.width // 2, self.height // 2
        btn_w = round(340 * s)
        btn_h = round(52 * s)
        self.btn_start = pygame.Rect(cx - btn_w // 2, cy - round(25 * s), btn_w, btn_h)
        self.btn_ai = pygame.Rect(cx - btn_w // 2, cy + round(40 * s), btn_w, btn_h)

        self.btn_restart = pygame.Rect(cx - btn_w // 2, cy + round(5 * s), btn_w, btn_h)
        self.btn_restart_ai = pygame.Rect(cx - btn_w // 2, cy + round(70 * s), btn_w, btn_h)

    def reset(self):
        self.hp, self.max_hp = 100, 100
        self.xp, self.max_xp = 0, 100
        self.level = 1
        self.kill_count = 0
        self.xp_szorzo = 1
        self.sebzes_csokkentes = 0
        self.aktualis_upgradek = []
        self.start_ticks = pygame.time.get_ticks()
        self.elapsed_time = 0
        self.total_paused_time = 0
        self.state = "PLAYING"
        self.paused = False

    def set_upgradek(self, lista):
        self.aktualis_upgradek = lista

    def add_xp(self, ertek):
        if self.state == "GAME_OVER":
            return
        self.xp += round(ertek * self.xp_szorzo)
        if self.xp >= self.max_xp and self.state == "PLAYING":
            self.aktualis_upgradek = []
            self.state = "LEVEL_UP"
            self.paused = True
            self.pause_start_time = pygame.time.get_ticks()

    def sebzodik(self, ertek):
        if self.state != "PLAYING":
            return
        valodi_sebzes = max(1, ertek - self.sebzes_csokkentes)
        self.hp -= valodi_sebzes
        if self.hp <= 0:
            self.hp = 0
            self.state = "GAME_OVER"

    def kattintas_kezeles(self, mouse_pos):
        if self.state == "START":
            if self.btn_start.collidepoint(mouse_pos):
                return "START_HUMAN"
            if self.ai_elerheto and self.btn_ai.collidepoint(mouse_pos):
                return "START_AI"
        elif self.state == "GAME_OVER":
            if self.btn_restart.collidepoint(mouse_pos):
                return "START_HUMAN"
            if self.ai_elerheto and self.btn_restart_ai.collidepoint(mouse_pos):
                return "START_AI"
        elif self.state == "PLAYING":
            if self.ai_elerheto and self.btn_hud_ai.collidepoint(mouse_pos):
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
            hatar_ms = JATEKIDO_MP * 1000
            eltelt = pygame.time.get_ticks() - self.start_ticks - self.total_paused_time
            self.elapsed_time = min(eltelt, hatar_ms)
            if self.elapsed_time >= hatar_ms:
                self.state = "GAME_OVER"

    def _rajzol_gomb(self, screen, rect, szoveg, font, bg, bg_hover, border, border_hover, mouse_pos, radius=10):
        hover = rect.collidepoint(mouse_pos)
        r = max(4, round(radius * self.skala))
        pygame.draw.rect(screen, bg_hover if hover else bg, rect, border_radius=r)
        pygame.draw.rect(screen, border_hover if hover else border, rect, max(2, round(2.5 * self.skala)), border_radius=r)
        txt = font.render(szoveg, True, (255, 255, 255))
        screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    def _rajzol_hud(self, screen):
        xp_r = self._hud_xp_rect
        pygame.draw.rect(screen, (50, 50, 50), xp_r)
        kitoltott_xp = round(xp_r.width * min(1.0, self.xp / max(1, self.max_xp)))
        pygame.draw.rect(screen, (0, 150, 255), (xp_r.x, xp_r.y, kitoltott_xp, xp_r.height))
        xp_text = self.font_small.render(f"Szint: {self.level}  XP: {self.xp}/{self.max_xp}", True, (255, 255, 255))
        screen.blit(xp_text, (xp_r.x + round(10 * self.skala), xp_r.centery - xp_text.get_height() // 2))

        hp_r = self._hud_hp_rect
        pygame.draw.rect(screen, (255, 0, 0), hp_r)
        kitoltott_hp = round(hp_r.width * max(0.0, self.hp / max(1, self.max_hp)))
        pygame.draw.rect(screen, (0, 255, 0), (hp_r.x, hp_r.y, kitoltott_hp, hp_r.height))
        hp_text = self.font_small.render(f"Életerő: {self.hp}/{self.max_hp}", True, (255, 255, 255))
        screen.blit(hp_text, (hp_r.x + round(8 * self.skala), hp_r.centery - hp_text.get_height() // 2))

        mouse_pos = pygame.mouse.get_pos()
        if self.ai_mod:
            self._rajzol_gomb(
                screen, self.btn_hud_ai, "AI bekapcsolva (F2)", self.font_tiny,
                (130, 40, 160), (160, 55, 195), (240, 180, 255), (255, 210, 255),
                mouse_pos, radius=8,
            )
        else:
            cimke = "AI átvétel (F2)" if self.ai_elerheto else "AI nem érhető el"
            self._rajzol_gomb(
                screen, self.btn_hud_ai, cimke, self.font_tiny,
                (55, 55, 75), (75, 75, 100), (160, 160, 190), (200, 200, 230),
                mouse_pos, radius=8,
            )

        stat_szoveg = f"Idő: {self.elapsed_time // 1000}/{JATEKIDO_MP} s | Legyőzött ellenfelek: {self.kill_count}"
        stat_text = self.font_small.render(stat_szoveg, True, (255, 255, 255))
        stat_x = self.width - stat_text.get_width() - self._hud_margin
        if stat_x <= self.btn_hud_ai.right + self._hud_margin:
            stat_szoveg = f"{self.elapsed_time // 1000}/{JATEKIDO_MP} s | Ölés: {self.kill_count}"
            stat_text = self.font_small.render(stat_szoveg, True, (255, 255, 255))
            stat_x = self.width - stat_text.get_width() - self._hud_margin
        screen.blit(stat_text, (stat_x, hp_r.centery - stat_text.get_height() // 2))

    def _rajzol_level_up(self, screen):
        s = self.skala
        screen.blit(self._overlay, (0, 0))

        lvl_text = self.font_large.render("Szintlépés! Válassz fejlesztést:", True, (255, 215, 0))
        screen.blit(lvl_text, (self.width // 2 - lvl_text.get_width() // 2, self.cards[0].top - round(88 * s)))

        if self.ai_mod:
            ai_info = self.font_small.render("AI mód: az első kártya kiválasztása", True, (255, 220, 120))
            screen.blit(ai_info, (self.width // 2 - ai_info.get_width() // 2, self.cards[0].top - round(38 * s)))

        header_h = round(56 * s)
        card_radius = max(6, round(12 * s))
        mouse_pos = pygame.mouse.get_pos()

        for i, card in enumerate(self.cards):
            if i >= len(self.aktualis_upgradek):
                continue

            upgrade = self.aktualis_upgradek[i]
            pygame.draw.rect(screen, (45, 45, 70), card, border_radius=card_radius)

            if upgrade.get("ritka"):
                jelzes = "RITKA · EGYSZERI" if upgrade.get("egyszeri") else "RITKA"
                ritka_text = self.font_tiny.render(jelzes, True, (255, 215, 0))
                screen.blit(ritka_text, (card.centerx - ritka_text.get_width() // 2, card.bottom - round(34 * s)))

            header_rect = pygame.Rect(card.x, card.y, card.width, header_h)
            pygame.draw.rect(screen, upgrade["szin"], header_rect, border_radius=card_radius)
            pygame.draw.rect(screen, upgrade["szin"], (card.x, card.y + header_h // 2, card.width, header_h - header_h // 2))

            nev_text = self.font_mid.render(upgrade["nev"], True, (255, 255, 255))
            if nev_text.get_width() > card.width - round(12 * s):
                nev_text = self.font_small.render(upgrade["nev"], True, (255, 255, 255))
            if nev_text.get_width() > card.width - round(12 * s):
                nev_text = self.font_tiny.render(upgrade["nev"], True, (255, 255, 255))
            screen.blit(nev_text, (card.centerx - nev_text.get_width() // 2, card.y + (header_h - nev_text.get_height()) // 2))

            for j, sor in enumerate(upgrade["leiras"]):
                sor_text = self.font_tiny.render(sor, True, (210, 210, 230))
                screen.blit(sor_text, (card.centerx - sor_text.get_width() // 2, card.y + header_h + round(22 * s) + j * round(26 * s)))

            hover = card.collidepoint(mouse_pos)
            border_szin = (255, 255, 100) if hover else (160, 160, 180)
            border_sz = max(2, round((3 if hover else 2) * s))
            pygame.draw.rect(screen, border_szin, card, border_sz, border_radius=card_radius)

    def rajzol(self, screen):
        s = self.skala
        cx, cy = self.width // 2, self.height // 2
        mouse_pos = pygame.mouse.get_pos()

        if self.state == "START":
            title = self.font_large.render("Void Swarm", True, (255, 255, 255))
            screen.blit(title, (cx - title.get_width() // 2, cy - round(130 * s)))

            sub = self.font_small.render("Válassz játékmódot az indításhoz:", True, (200, 200, 220))
            screen.blit(sub, (cx - sub.get_width() // 2, cy - round(70 * s)))

            self._rajzol_gomb(
                screen, self.btn_start, "Játék indítása (Enter)", self.font_mid,
                (35, 85, 160), (45, 110, 200), (80, 140, 220), (120, 190, 255),
                mouse_pos,
            )
            ai_cimke = "AI indítása (F2)" if self.ai_elerheto else "AI nem érhető el"
            self._rajzol_gomb(
                screen, self.btn_ai, ai_cimke, self.font_mid,
                (120, 40, 150), (155, 55, 190), (190, 100, 230), (240, 160, 255),
                mouse_pos,
            )

            help_text = self.font_small.render("WASD: mozgás | F11: teljes képernyő / ablak | Esc: kilépés", True, (180, 180, 200))
            screen.blit(help_text, (cx - help_text.get_width() // 2, cy + round(120 * s)))

        elif self.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
            self._rajzol_hud(screen)

            if self.state == "LEVEL_UP":
                self._rajzol_level_up(screen)

            elif self.state == "GAME_OVER":
                screen.blit(self._overlay, (0, 0))
                if self.hp > 0:
                    over_text = self.font_large.render("Túlélted a két percet!", True, (180, 245, 180))
                else:
                    over_text = self.font_large.render("A hajó megsemmisült", True, (255, 60, 60))
                screen.blit(over_text, (cx - over_text.get_width() // 2, cy - round(110 * s)))

                stats_txt = self.font_small.render(
                    f"Szint: {self.level}  |  Legyőzött ellenfelek: {self.kill_count}  |  Idő: {self.elapsed_time // 1000} s",
                    True, (220, 220, 240)
                )
                screen.blit(stats_txt, (cx - stats_txt.get_width() // 2, cy - round(52 * s)))

                self._rajzol_gomb(
                    screen, self.btn_restart, "Új játék (Enter)", self.font_mid,
                    (35, 85, 160), (45, 110, 200), (80, 140, 220), (120, 190, 255),
                    mouse_pos,
                )
                ai_res_cimke = "AI újraindítása (F2)" if self.ai_elerheto else "AI nem érhető el"
                self._rajzol_gomb(
                    screen, self.btn_restart_ai, ai_res_cimke, self.font_mid,
                    (120, 40, 150), (155, 55, 190), (190, 100, 230), (240, 160, 255),
                    mouse_pos,
                )

                hint = self.font_tiny.render("Esc: kilépés", True, (170, 170, 190))
                screen.blit(hint, (cx - hint.get_width() // 2, cy + round(140 * s)))
