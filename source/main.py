import pygame
import random
import sys
from sprite_entitasok import Hajo, Ellenseg, Lovedek, Akadaly
from ui_motor import JatekAllapot
from fegyver_motor import FegyverKezelo
from upgrades import UPGRADES, alkalmaz_upgrade

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

ui = JatekAllapot(WIDTH, HEIGHT)
hajo = Hajo()
fegyverek = FegyverKezelo()
ellensegek = []
akadalyok = []

SPAWN_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_EVENT, 500)

AKADALY_SPAWN_EVENT = pygame.USEREVENT + 2
pygame.time.set_timer(AKADALY_SPAWN_EVENT, 4000)

AKADALY_MAX = 10

hatter_kep = pygame.image.load("../assets/hatter.jpg").convert()
hatter_kep = pygame.transform.scale(hatter_kep, (WIDTH, HEIGHT))

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if ui.state in ("START", "GAME_OVER") and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            ui.reset()
            hajo = Hajo()
            fegyverek = FegyverKezelo()
            ellensegek.clear()
            akadalyok.clear()

        elif ui.state == "PLAYING" and not ui.paused:
            if event.type == SPAWN_EVENT:
                cam_x, cam_y = hajo.poz.x - WIDTH / 2, hajo.poz.y - HEIGHT / 2
                side = random.choice([1, 2, 3, 4])
                if side == 1:   pos = (cam_x + random.randint(0, WIDTH), cam_y - 50)
                elif side == 2: pos = (cam_x + random.randint(0, WIDTH), cam_y + HEIGHT + 50)
                elif side == 3: pos = (cam_x - 50, cam_y + random.randint(0, HEIGHT))
                else:           pos = (cam_x + WIDTH + 50, cam_y + random.randint(0, HEIGHT))
                ellensegek.append(Ellenseg(pos[0], pos[1]))

            if event.type == AKADALY_SPAWN_EVENT:
                cam_x, cam_y = hajo.poz.x - WIDTH / 2, hajo.poz.y - HEIGHT / 2
                ax = cam_x + random.randint(-200, WIDTH + 200)
                ay = cam_y + random.randint(-200, HEIGHT + 200)
                if len(akadalyok) >= AKADALY_MAX:
                    akadalyok[0].halvanyt()
                akadalyok.append(Akadaly(ax, ay))

        elif ui.state == "LEVEL_UP" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            valasztott = ui.kattintas_kezeles(pygame.mouse.get_pos())
            if valasztott:
                alkalmaz_upgrade(valasztott["id"], hajo, fegyverek, ui)

    if ui.state == "LEVEL_UP" and not ui.aktualis_upgradek:
        ui.set_upgradek(random.sample(UPGRADES, 3))

    if ui.state == "PLAYING" and not ui.paused:
        ui.frissit_ido()
        gombok = pygame.key.get_pressed()
        hajo.mozog(gombok, dt)

        for e in ellensegek[:]:
            e.mozog(hajo.poz, dt)
            if hajo.get_rect().colliderect(e.get_rect()):
                ui.sebzodik(15)
                ellensegek.remove(e)
                continue
            for ak in akadalyok:
                if e.get_rect().colliderect(ak.get_rect()):
                    irany = e.poz - ak.poz
                    if irany.length() > 0:
                        e.poz += irany.normalize() * 60 * dt

        for ak in akadalyok[:]:
            ak.frissit(dt)
            if not ak.elo():
                akadalyok.remove(ak)
                continue
            if hajo.get_rect().colliderect(ak.get_rect()):
                irany = hajo.poz - ak.poz
                if irany.length() > 0:
                    hajo.poz += irany.normalize() * 200 * dt

        aktualis_ido = pygame.time.get_ticks()
        fegyverek.frissit(aktualis_ido, dt, hajo.poz, ellensegek, ui, akadalyok)

    screen.fill((30, 30, 40))

    if ui.state in ("PLAYING", "LEVEL_UP", "GAME_OVER"):
        cam_offset_x = hajo.poz.x - WIDTH / 2 + 20
        cam_offset_y = hajo.poz.y - HEIGHT / 2 + 20

        bg_w = hatter_kep.get_width()
        bg_h = hatter_kep.get_height()
        eltolas_x = -cam_offset_x % bg_w
        eltolas_y = -cam_offset_y % bg_h

        for x in range(int(eltolas_x) - bg_w, WIDTH, bg_w):
            for y in range(int(eltolas_y) - bg_h, HEIGHT, bg_h):
                screen.blit(hatter_kep, (x, y))

        for ak in akadalyok:
            ak.rajzol(screen, cam_offset_x, cam_offset_y)

        for e in ellensegek:
            e.rajzol(screen, cam_offset_x, cam_offset_y)

        fegyverek.rajzol(screen, cam_offset_x, cam_offset_y, hajo.poz)

        eger_poz = pygame.mouse.get_pos()
        hajo.rajzol(screen, cam_offset_x, cam_offset_y, eger_poz)

    ui.rajzol(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()
