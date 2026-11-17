import pygame
import random
import sys
from sprite_entitasok import Hajo, Ellenseg, Lovedek, Akadaly
from ui_motor import JatekAllapot
from fegyver_motor import FegyverKezelo
from upgrades import sorsol_upgradek, alkalmaz_upgrade
from eroforrasok import asset

pygame.init()
WIDTH, HEIGHT = 800, 600
fullscreen = False
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
pygame.display.set_caption("Void Swarm – F11: teljes képernyő")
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

hatter_kep = pygame.image.load(asset("hatter.jpg")).convert()
hatter_kep = pygame.transform.scale(hatter_kep, (WIDTH, HEIGHT))

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            fullscreen = not fullscreen
            flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else 0)
            screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
            continue
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and fullscreen:
            fullscreen = False
            screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
            continue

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
        ui.set_upgradek(sorsol_upgradek(fegyverek))

    if ui.state == "PLAYING" and not ui.paused:
        ui.frissit_ido()
        gombok = pygame.key.get_pressed()
        hajo.mozog(gombok, dt)

        for e in ellensegek[:]:
            e.mozog(hajo.poz, dt)
            if hajo.get_rect().colliderect(e.get_rect()):
                ui.sebzodik(15)
                ellensegek.remove(e)
                if ui.state == "GAME_OVER":
                    break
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

        if ui.state == "PLAYING":
            
            fegyverek.frissit(ui.elapsed_time, dt, hajo.poz, ellensegek, ui, akadalyok)
            for xp in fegyverek.xp_targyak[:]:
                if hajo.get_rect().colliderect(xp.get_rect()):
                    fegyverek.xp_targyak.remove(xp)
                    ui.add_xp(xp.ertek)
                    if ui.state == "LEVEL_UP":
                        break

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

        for xp in fegyverek.xp_targyak:
            xp.rajzol(screen, cam_offset_x, cam_offset_y)

        for e in ellensegek:
            e.rajzol(screen, cam_offset_x, cam_offset_y)

        fegyverek.rajzol(screen, cam_offset_x, cam_offset_y, hajo.poz)

        eger_poz = pygame.mouse.get_pos()
        hajo.rajzol(screen, cam_offset_x, cam_offset_y, eger_poz)

    ui.rajzol(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()
