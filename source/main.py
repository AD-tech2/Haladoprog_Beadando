import pygame
import random
import sys
from sprite_entitasok import Hajo, Ellenseg, Lovedek
from ui_motor import JatekAllapot
from fegyver_motor import FegyverKezelo

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Objektumok létrehozása
ui = JatekAllapot(WIDTH, HEIGHT)
hajo = Hajo()
fegyverek = FegyverKezelo()
ellensegek = []
# A régi 'lovedekek = []' lista törölve, mert azt már a FegyverKezelo intézi!

# Csak az ellenség spawn időzítő maradt
SPAWN_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_EVENT, 1000)

hatter_kep = pygame.image.load("../assets/hatter.jpg").convert()
hatter_kep = pygame.transform.scale(hatter_kep, (WIDTH, HEIGHT))

running = True
while running:
    dt = clock.tick(60) / 1000.0

    # --- 1. ESEMÉNYEK ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if ui.state in ("START", "GAME_OVER") and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            ui.reset()
            hajo = Hajo() # Új hajó
            ellensegek.clear()
            fegyverek.lovedekek.clear() # Kitöröljük a fegyvermotor régi lövedékeit is
            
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

        # Új fegyverrendszer frissítése (Lövés + AOE)
        aktualis_ido = pygame.time.get_ticks()
        fegyverek.frissit(aktualis_ido, dt, hajo.poz, ellensegek, ui)


    # --- 3. RENDERELÉS ---
    screen.fill((30, 30, 40)) # Képernyő törlése minden képkocka elején

    if ui.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
        cam_offset_x = hajo.poz.x - WIDTH/2 + 20
        cam_offset_y = hajo.poz.y - HEIGHT/2 + 20

        # --- VÉGTELEN HÁTTÉR MOZGATÁSA ÉS CSEMPÉZÉSE ---
        bg_w = hatter_kep.get_width()
        bg_h = hatter_kep.get_height()
        
        eltolas_x = -cam_offset_x % bg_w
        eltolas_y = -cam_offset_y % bg_h
        
        for x in range(int(eltolas_x) - bg_w, WIDTH, bg_w):
            for y in range(int(eltolas_y) - bg_h, HEIGHT, bg_h):
                screen.blit(hatter_kep, (x, y))
        # -----------------------------------------------

        # Entitások rajzolása
        for e in ellensegek: e.rajzol(screen, cam_offset_x, cam_offset_y)
        
        # Lövedékek rajzolása a fegyverkezelőből
        fegyverek.rajzol(screen, cam_offset_x, cam_offset_y, hajo.poz)

        # A hajót rajzoljuk legutoljára, hogy a lövedékek és a hajó "alatt" legyenek
        eger_poz = pygame.mouse.get_pos()
        hajo.rajzol(screen, cam_offset_x, cam_offset_y, eger_poz)

    # UI-t MINDIG rárajzoljuk a legtetejére
    ui.rajzol(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()