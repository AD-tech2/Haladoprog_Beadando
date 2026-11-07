import pygame
import math
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Sprite és Forgatás Teszt")
clock = pygame.time.Clock()

# --- 1. SPRITE-OK (KÉPEK) ELŐKÉSZÍTÉSE ---
# Ha lesznek valódi képfájljaitok, így tudjátok betölteni őket:
# hajo_kep = pygame.image.load("assets/hajo.png").convert_alpha()
# hajo_kep = pygame.transform.scale(hajo_kep, (60, 60))

# Amíg nincsenek képek, generálunk grafikákat kódból (Surface):
hajo_kep = pygame.Surface((60, 60), pygame.SRCALPHA)
pygame.draw.polygon(hajo_kep, (0, 255, 255), [(30, 0), (0, 60), (60, 60)]) # Ciánkék nyíl/űrhajó

ellenseg_kep = pygame.Surface((40, 40), pygame.SRCALPHA)
pygame.draw.circle(ellenseg_kep, (255, 50, 50), (20, 20), 20) # Piros kör az ellenségnek

# Játékos adatai
hajo_poz = pygame.math.Vector2(400, 300)
sebesseg = 300

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- 2. MOZGÁS ---
    keys = pygame.key.get_pressed()
    move = pygame.math.Vector2(0, 0)
    if keys[pygame.K_w]: move.y -= 1
    if keys[pygame.K_s]: move.y += 1
    if keys[pygame.K_a]: move.x -= 1
    if keys[pygame.K_d]: move.x += 1
    if move.length() > 0:
        hajo_poz += move.normalize() * sebesseg * dt

    # --- 3. FORGATÁS AZ EGÉR FELÉ ---
    eger_x, eger_y = pygame.mouse.get_pos()
    
    # Kiszámoljuk a szöget az űrhajó és az egér között (atan2 matematika)
    dx, dy = eger_x - hajo_poz.x, eger_y - hajo_poz.y
    szog = math.degrees(math.atan2(-dy, dx)) - 90  # A -90 fok igazítja a kép tetejét a kurzorhoz

    # Elforgatjuk a képet. 
    # FONTOS: Mindig az eredeti 'hajo_kep'-et forgatjuk, hogy ne torzuljon el a grafika!
    forgatott_hajo = pygame.transform.rotate(hajo_kep, szog)
    
    # Az elforgatott kép új befoglaló dobozát (Rect) a hajó pontos középpontjához igazítjuk
    hajo_rect = forgatott_hajo.get_rect(center=(int(hajo_poz.x), int(hajo_poz.y)))

    # --- 4. RAJZOLÁS (BLIT) ---
    screen.fill((10, 10, 20)) # Sötét űr törlése

    # Kirajzolunk egy teszt ellenséget fix helyre
    ellenseg_rect = ellenseg_kep.get_rect(center=(200, 200))
    screen.blit(ellenseg_kep, ellenseg_rect.topleft)

    # Kirajzoljuk (rábélyegezzük) a forgatott űrhajót
    screen.blit(forgatott_hajo, hajo_rect.topleft)

    pygame.display.flip()

pygame.quit()
sys.exit()