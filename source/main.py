import pygame
import random
import sys
from entitasok import Hajo, Ellenseg, Lovedek  # 1. Fejlesztő kódjának hívása
from ui_motor import JatekAllapot
from sprite_entitasok import Hajo, Ellenseg, Lovedek             # 2. Fejlesztő kódjának hívása

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Objektumok létrehozása
ui = JatekAllapot(WIDTH, HEIGHT)
hajo = Hajo()
ellensegek = []
lovedekek = []

SPAWN_EVENT = pygame.USEREVENT + 1
LOVES_EVENT = pygame.USEREVENT + 2
pygame.time.set_timer(SPAWN_EVENT, 1000)
pygame.time.set_timer(LOVES_EVENT, 500)

hatter_kep = pygame.image.load("../assets/hatter.jpg").convert()
hatter_kep = pygame.transform.scale(hatter_kep, (WIDTH, HEIGHT))

running = True
while running:
    dt = clock.tick(60) / 1000.0
    # --- 3. RENDERELÉS ---
    if ui.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
        cam_offset_x = hajo.poz.x - WIDTH/2 + 20
        cam_offset_y = hajo.poz.y - HEIGHT/2 + 20
        
        # --- VÉGTELEN HÁTTÉR MOZGATÁSA ÉS CSEMPÉZÉSE ---
        bg_w = hatter_kep.get_width()
        bg_h = hatter_kep.get_height()
        
        # Maradékos osztás (%): így az eltolás sosem nő a végtelenségig, 
        # hanem egy folyamatosan ismétlődő csúszást kapunk
        eltolas_x = -cam_offset_x % bg_w
        eltolas_y = -cam_offset_y % bg_h
        
        # Kitöltjük a képernyőt a háttérképpel, picit túllógva a széleken, hogy ne villogjon
        for x in range(int(eltolas_x) - bg_w, WIDTH, bg_w):
            for y in range(int(eltolas_y) - bg_h, HEIGHT, bg_h):
                screen.blit(hatter_kep, (x, y))
        # -----------------------------------------------
        
        # Ezután jönnek az entitások, amiket már megírtál:
        eger_poz = pygame.mouse.get_pos()
        hajo.rajzol(screen, cam_offset_x, cam_offset_y, eger_poz)
        
        for e in ellensegek: e.rajzol(screen, cam_offset_x, cam_offset_y)
        for lov in lovedekek: lov.rajzol(screen, cam_offset_x, cam_offset_y)

    # --- 1. ESEMÉNYEK ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if ui.state in ("START", "GAME_OVER") and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            ui.reset()
            hajo = Hajo() # Új hajó
            ellensegek.clear()
            lovedekek.clear()
            
        elif ui.state == "PLAYING" and not ui.paused:
            if event.type == SPAWN_EVENT:
                cam_x, cam_y = hajo.poz.x - WIDTH/2, hajo.poz.y - HEIGHT/2
                # Véletlenszerű hely a képernyőn kívül
                side = random.choice([1, 2, 3, 4])
                if side == 1:   pos = (cam_x + random.randint(0, WIDTH), cam_y - 50)
                elif side == 2: pos = (cam_x + random.randint(0, WIDTH), cam_y + HEIGHT + 50)
                elif side == 3: pos = (cam_x - 50, cam_y + random.randint(0, HEIGHT))
                else:           pos = (cam_x + WIDTH + 50, cam_y + random.randint(0, HEIGHT))
                
                ellensegek.append(Ellenseg(pos[0], pos[1]))
                
            elif event.type == LOVES_EVENT:
                if len(ellensegek) > 0:
                    legkozelebbi = min(ellensegek, key=lambda e: hajo.poz.distance_to(e.poz))
                    irany = legkozelebbi.poz - hajo.poz
                    if irany.length() > 0:
                        lovedekek.append(Lovedek(hajo.poz, irany.normalize()))
                        
        elif ui.state == "LEVEL_UP" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            ui.kattintas_kezeles(pygame.mouse.get_pos())

    # --- 2. JÁTÉK LOGIKA ---
    if ui.state == "PLAYING" and not ui.paused:
        ui.frissit_ido()
        gombok = pygame.key.get_pressed()
        hajo.mozog(gombok, dt)

        # Ellenség mozgás és ütközés a hajóval
        for e in ellensegek[:]:
            e.mozog(hajo.poz, dt)
            if hajo.get_rect().colliderect(e.get_rect()):
                ui.sebzodik(15)
                ellensegek.remove(e)

        # Lövedék mozgás és ütközés az ellenséggel
        for lov in lovedekek[:]:
            lov.mozog(dt)
            hit = False
            for e in ellensegek[:]:
                if lov.get_rect().colliderect(e.get_rect()):
                    hit = True
                    ellensegek.remove(e)
                    ui.kill_count += 1
                    ui.add_xp(30)
                    break 
            
            if hit or lov.poz.distance_to(hajo.poz) > 1000:
                lovedekek.remove(lov)

    # --- 3. RENDERELÉS ---
    if ui.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
        cam_offset_x = hajo.poz.x - WIDTH/2 + 20
        cam_offset_y = hajo.poz.y - HEIGHT/2 + 20

        eger_poz = pygame.mouse.get_pos()
        hajo.rajzol(screen, cam_offset_x, cam_offset_y, eger_poz)

        for e in ellensegek: e.rajzol(screen, cam_offset_x, cam_offset_y)
        for lov in lovedekek: lov.rajzol(screen, cam_offset_x, cam_offset_y)

    # UI-t MINDIG rárajzoljuk a tetejére
    ui.rajzol(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()