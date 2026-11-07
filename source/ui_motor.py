import pygame

class JatekAllapot:
    def __init__(self, szelesseg, magassag):
        self.width = szelesseg
        self.height = magassag
        # A betűtípusokat itt hozzuk létre, hogy a Pygame.init() után fussanak le
        self.font_large = pygame.font.SysFont(None, 64)
        self.font_small = pygame.font.SysFont(None, 32)
        
        self.state = "START"
        self.paused = False
        
        self.hp, self.max_hp = 100, 100
        self.xp, self.max_xp = 0, 100
        self.level = 1
        self.kill_count = 0
        
        self.start_ticks = 0
        self.elapsed_time = 0
        self.pause_start_time = 0
        self.total_paused_time = 0
        
        card_w, card_h = 150, 200
        self.cards = [
            pygame.Rect(self.width//2 - 250, self.height//2 - 100, card_w, card_h),
            pygame.Rect(self.width//2 - 75,  self.height//2 - 100, card_w, card_h),
            pygame.Rect(self.width//2 + 100, self.height//2 - 100, card_w, card_h)
        ]

    def reset(self):
        self.hp, self.max_hp = 100, 100
        self.xp, self.max_xp = 0, 100
        self.level = 1
        self.kill_count = 0
        self.start_ticks = pygame.time.get_ticks()
        self.total_paused_time = 0
        self.state = "PLAYING"
        self.paused = False

    def add_xp(self, ertek):
        self.xp += ertek
        if self.xp >= self.max_xp:
            self.state = "LEVEL_UP"
            self.paused = True
            self.pause_start_time = pygame.time.get_ticks()

    def sebzodik(self, ertek):
        self.hp -= ertek
        if self.hp <= 0:
            self.hp = 0
            self.state = "GAME_OVER"

    def kattintas_kezeles(self, mouse_pos):
        if self.state == "LEVEL_UP":
            for card in self.cards:
                if card.collidepoint(mouse_pos):
                    self.xp = self.xp - self.max_xp
                    self.max_xp = int(self.max_xp * 1.2)
                    self.level += 1
                    self.hp = min(self.hp + 20, self.max_hp) # Gyógyulás
                    self.state = "PLAYING"
                    self.paused = False
                    self.total_paused_time += pygame.time.get_ticks() - self.pause_start_time
                    return True
        return False

    def frissit_ido(self):
        if not self.paused and self.state == "PLAYING":
            self.elapsed_time = pygame.time.get_ticks() - self.start_ticks - self.total_paused_time

    def rajzol(self, screen):
        if self.state == "START":
            title = self.font_large.render("Űrtúlélő - Indítás: ENTER", True, (255, 255, 255))
            screen.blit(title, (self.width//2 - title.get_width()//2, self.height//2))
            
        elif self.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
            # Sávok rajzolása
            pygame.draw.rect(screen, (50, 50, 50), (10, 10, self.width - 20, 20))
            pygame.draw.rect(screen, (0, 150, 255), (10, 10, (self.width - 20) * (self.xp / self.max_xp), 20))
            xp_text = self.font_small.render(f"Szint: {self.level}  XP: {self.xp}/{self.max_xp}", True, (255, 255, 255))
            screen.blit(xp_text, (20, 12))

            pygame.draw.rect(screen, (255, 0, 0), (10, 40, 200, 25))
            pygame.draw.rect(screen, (0, 255, 0), (10, 40, 200 * (self.hp / self.max_hp), 25))
            hp_text = self.font_small.render(f"HP: {self.hp}/{self.max_hp}", True, (255, 255, 255))
            screen.blit(hp_text, (15, 42))

            stat_text = self.font_small.render(f"Idő: {self.elapsed_time // 1000}s | Kill: {self.kill_count}", True, (255, 255, 255))
            screen.blit(stat_text, (self.width - 220, 40))

            if self.state == "LEVEL_UP":
                overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                screen.blit(overlay, (0, 0))
                
                lvl_text = self.font_large.render("Szintlépés! Válassz kártyát:", True, (255, 215, 0))
                screen.blit(lvl_text, (self.width//2 - lvl_text.get_width()//2, self.height//2 - 200))
                
                for i, card in enumerate(self.cards):
                    pygame.draw.rect(screen, (60, 60, 90), card, border_radius=10)
                    pygame.draw.rect(screen, (200, 200, 200), card, 3, border_radius=10)
                    card_text = self.font_small.render(f"Fejlesztés {i+1}", True, (255, 255, 255))
                    screen.blit(card_text, (card.x + 15, card.y + 80))
                    
            elif self.state == "GAME_OVER":
                over_text = self.font_large.render("HAJÓ MEGSEMMISÜLT - Újra: ENTER", True, (255, 50, 50))
                screen.blit(over_text, (self.width//2 - over_text.get_width()//2, self.height//2 - 50))