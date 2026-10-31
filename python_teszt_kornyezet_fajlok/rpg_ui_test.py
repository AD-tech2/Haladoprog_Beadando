import pygame
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RPG UI Teszt")
clock = pygame.time.Clock()
font_large = pygame.font.SysFont(None, 64)
font_small = pygame.font.SysFont(None, 32)

# Állapotok és változók
state = "START"  # Lehetséges állapotok: START, PLAYING, LEVEL_UP, GAME_OVER
paused = False
hp, max_hp = 100, 100
xp, max_xp = 0, 100
level = 1
start_ticks = 0
elapsed_time = 0
pause_start_time = 0
total_paused_time = 0

# Szintlépés kártyák (Rect objektumok a kattintás érzékeléséhez)
card_w, card_h = 150, 200
cards = [
    pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 100, card_w, card_h),
    pygame.Rect(WIDTH//2 - 75,  HEIGHT//2 - 100, card_w, card_h),
    pygame.Rect(WIDTH//2 + 100, HEIGHT//2 - 100, card_w, card_h)
]

def reset_game():
    global hp, xp, level, start_ticks, total_paused_time, state
    hp, xp = max_hp, 0
    level = 1
    start_ticks = pygame.time.get_ticks()
    total_paused_time = 0
    state = "PLAYING"

def draw_ui():
    # Felső XP sáv (széltől szélig)
    pygame.draw.rect(screen, (50, 50, 50), (10, 10, WIDTH - 20, 20))
    pygame.draw.rect(screen, (0, 150, 255), (10, 10, (WIDTH - 20) * (xp / max_xp), 20))
    xp_text = font_small.render(f"Szint: {level}  XP: {xp}/{max_xp}", True, (255, 255, 255))
    screen.blit(xp_text, (20, 12))

    # HP sáv
    pygame.draw.rect(screen, (255, 0, 0), (10, 40, 200, 25))
    pygame.draw.rect(screen, (0, 255, 0), (10, 40, 200 * (hp / max_hp), 25))
    hp_text = font_small.render(f"HP: {hp}/{max_hp}", True, (255, 255, 255))
    screen.blit(hp_text, (15, 42))

    # Időmérő
    time_text = font_small.render(f"Idő: {elapsed_time // 1000}s", True, (255, 255, 255))
    screen.blit(time_text, (WIDTH - 120, 40))

running = True
while running:
    screen.fill((30, 30, 40))
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if state in ("START", "GAME_OVER") and event.key == pygame.K_RETURN:
                reset_game()
            elif state == "PLAYING":
                # Szimuláció gombokkal
                if event.key == pygame.K_SPACE:  # XP növelése
                    xp += 35
                    if xp >= max_xp:
                        state = "LEVEL_UP"
                        paused = True
                        pause_start_time = pygame.time.get_ticks()
                if event.key == pygame.K_h:  # HP csökkentése (sebződés)
                    hp -= 25
                    if hp <= 0:
                        hp = 0
                        state = "GAME_OVER"
                        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state == "LEVEL_UP":
                mouse_pos = pygame.mouse.get_pos()
                for card in cards:
                    if card.collidepoint(mouse_pos):
                        # Kártya kiválasztása, szintlépés nyugtázása
                        xp = xp - max_xp # Felesleges XP átvitele
                        max_xp = int(max_xp * 1.2) # Következő szint nehezebb
                        level += 1
                        state = "PLAYING"
                        paused = False
                        total_paused_time += pygame.time.get_ticks() - pause_start_time

    # Állapotgép (State Machine) renderelése és logikája
    if state == "START":
        title = font_large.render("RPG Teszt - Indítás: ENTER", True, (255, 255, 255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2))
        
    elif state == "PLAYING" or state == "LEVEL_UP" or state == "GAME_OVER":
        if not paused and state == "PLAYING":
            elapsed_time = pygame.time.get_ticks() - start_ticks - total_paused_time
            
        draw_ui()
        pygame.draw.circle(screen, (220, 20, 60), (WIDTH//2, HEIGHT//2), 20) # Karakter
        
        if state == "LEVEL_UP":
            # Sötétítő réteg (overlay)
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            lvl_text = font_large.render("Szintlépés! Válassz kártyát:", True, (255, 215, 0))
            screen.blit(lvl_text, (WIDTH//2 - lvl_text.get_width()//2, HEIGHT//2 - 200))
            
            # Kártyák rajzolása
            for i, card in enumerate(cards):
                pygame.draw.rect(screen, (60, 60, 90), card, border_radius=10)
                pygame.draw.rect(screen, (200, 200, 200), card, 3, border_radius=10)
                card_text = font_small.render(f"Képesség {i+1}", True, (255, 255, 255))
                screen.blit(card_text, (card.x + 15, card.y + 80))
                
        elif state == "GAME_OVER":
            over_text = font_large.render("MEGHALTÁL - Újra: ENTER", True, (255, 50, 50))
            screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 50))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()