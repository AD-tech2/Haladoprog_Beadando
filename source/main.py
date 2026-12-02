import random
import sys
import pygame
from sprite_entitasok import Hajo, Ellenseg, Akadaly, hatter_kep
from ui_motor import JatekAllapot
from fegyver_motor import FegyverKezelo
from upgrades import sorsol_upgradek, alkalmaz_upgrade
from eroforrasok import asset
from jatek_beallitasok import (
    MIN_ABLAK_MERET,
    ablak_letrehoz,
    kamera_eltolas,
    kezdo_ablak_meret,
    vilag_zoom,
)

try:
    from ai_jatekos import AIKezelo
except ImportError as hiba:
    AIKezelo = None
    print(f"Az AI mód nem érhető el: {hiba}")

AKADALY_MAX = 10
SPAWN_EVENT = pygame.USEREVENT + 1
AKADALY_SPAWN_EVENT = pygame.USEREVENT + 2


def main():
    pygame.init()
    ablak_meret = kezdo_ablak_meret()
    fullscreen = False
    screen = ablak_letrehoz(ablak_meret, fullscreen)
    width, height = screen.get_size()
    pygame.display.set_caption("Void Swarm – F11: teljes képernyő | F2: AI mód")
    clock = pygame.time.Clock()

    ui = JatekAllapot(width, height)
    hajo = Hajo()
    fegyverek = FegyverKezelo()
    ai_kezelo = AIKezelo() if AIKezelo is not None else None
    ui.ai_elerheto = ai_kezelo is not None and ai_kezelo.van_modell()
    ellensegek = []
    akadalyok = []
    ai_level_up_timer = None
    irany_poz = (width // 2, height // 2)

    def uj_menet(ai_mod=False):
        nonlocal hajo, fegyverek, ai_level_up_timer
        ui.reset()
        ui.ai_mod = ai_mod
        hajo = Hajo()
        fegyverek = FegyverKezelo()
        ellensegek.clear()
        akadalyok.clear()
        ai_level_up_timer = None

    pygame.time.set_timer(SPAWN_EVENT, 500)
    pygame.time.set_timer(AKADALY_SPAWN_EVENT, 4000)

    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        zoom = vilag_zoom(width, height)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
                break

            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                fullscreen = not fullscreen
                screen = ablak_letrehoz(ablak_meret, fullscreen)
                width, height = screen.get_size()
                ui.atmeretezes(width, height)
                continue

            if event.type == pygame.VIDEORESIZE and not fullscreen:
                uj_w = max(MIN_ABLAK_MERET[0], event.w)
                uj_h = max(MIN_ABLAK_MERET[1], event.h)
                ablak_meret = (uj_w, uj_h)
                if (uj_w, uj_h) != (event.w, event.h):
                    screen = ablak_letrehoz(ablak_meret, False)
                else:
                    screen = pygame.display.get_surface() or screen
                width, height = screen.get_size()
                ui.atmeretezes(width, height)
                continue

            if ui.state in ("START", "GAME_OVER") and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                uj_menet(ai_mod=False)

            elif ui.ai_elerheto and ui.state in ("START", "GAME_OVER") and event.type == pygame.KEYDOWN and event.key == pygame.K_F2:
                uj_menet(ai_mod=True)

            elif ui.ai_elerheto and ui.state == "PLAYING" and event.type == pygame.KEYDOWN and event.key == pygame.K_F2:
                ui.ai_mod = not ui.ai_mod

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                katt_eredmeny = ui.kattintas_kezeles(event.pos)
                if katt_eredmeny in ("START_HUMAN", "START_AI"):
                    uj_menet(ai_mod=(katt_eredmeny == "START_AI"))
                elif isinstance(katt_eredmeny, dict):
                    alkalmaz_upgrade(katt_eredmeny["id"], hajo, fegyverek, ui)
                    ai_level_up_timer = None

            elif ui.state == "PLAYING" and not ui.paused:
                if event.type == SPAWN_EVENT:
                    cam_x, cam_y, vis_w, vis_h = kamera_eltolas(hajo.poz, width, height, zoom)
                    vw, vh = max(1, int(vis_w)), max(1, int(vis_h))
                    side = random.choice([1, 2, 3, 4])
                    if side == 1:
                        pos = (cam_x + random.randint(0, vw), cam_y - 50)
                    elif side == 2:
                        pos = (cam_x + random.randint(0, vw), cam_y + vh + 50)
                    elif side == 3:
                        pos = (cam_x - 50, cam_y + random.randint(0, vh))
                    else:
                        pos = (cam_x + vw + 50, cam_y + random.randint(0, vh))
                    ellensegek.append(Ellenseg(pos[0], pos[1]))

                elif event.type == AKADALY_SPAWN_EVENT:
                    cam_x, cam_y, vis_w, vis_h = kamera_eltolas(hajo.poz, width, height, zoom)
                    ax = cam_x + random.randint(-200, int(vis_w) + 200)
                    ay = cam_y + random.randint(-200, int(vis_h) + 200)
                    if len(akadalyok) >= AKADALY_MAX:
                        regi = next((a for a in akadalyok if not a.halvanyas), None)
                        if regi is not None:
                            regi.halvanyt()
                    akadalyok.append(Akadaly(ax, ay))

        if not running:
            break

        if ui.state == "LEVEL_UP":
            if not ui.aktualis_upgradek:
                ui.set_upgradek(sorsol_upgradek(fegyverek))
            if ui.ai_mod:
                if ai_level_up_timer is None:
                    ai_level_up_timer = pygame.time.get_ticks()
                elif pygame.time.get_ticks() - ai_level_up_timer > 450:
                    ai_level_up_timer = None
                    if ui.cards and ui.aktualis_upgradek:
                        valasztott = ui.kattintas_kezeles(ui.cards[0].center)
                        if isinstance(valasztott, dict):
                            alkalmaz_upgrade(valasztott["id"], hajo, fegyverek, ui)

        ui.frissit_ido()
        zoom = vilag_zoom(width, height)

        if ui.state == "PLAYING" and not ui.paused:
            cam_offset_x, cam_offset_y, _, _ = kamera_eltolas(hajo.poz, width, height, zoom)

            if ui.ai_mod and ui.ai_elerheto:
                mx, my, irany_poz = ai_kezelo.dont(
                    hajo, ellensegek, fegyverek, ui, cam_offset_x, cam_offset_y, zoom, akadalyok
                )
                move = pygame.math.Vector2(mx, my)
                if move.length() > 0:
                    hajo.poz += move.normalize() * hajo.sebesseg * dt
            else:
                gombok = pygame.key.get_pressed()
                hajo.mozog(gombok, dt)
                irany_poz = pygame.mouse.get_pos()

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
            cam_offset_x, cam_offset_y, _, _ = kamera_eltolas(hajo.poz, width, height, zoom)

            bg = hatter_kep(asset("hatter.jpg"), round(zoom * 100))
            bg_w, bg_h = bg.get_size()
            eltolas_x = round((-cam_offset_x * zoom) % bg_w)
            eltolas_y = round((-cam_offset_y * zoom) % bg_h)

            for x in range(eltolas_x - bg_w, width, bg_w):
                for y in range(eltolas_y - bg_h, height, bg_h):
                    screen.blit(bg, (x, y))

            for ak in akadalyok:
                ak.rajzol(screen, cam_offset_x, cam_offset_y, zoom)

            for xp in fegyverek.xp_targyak:
                xp.rajzol(screen, cam_offset_x, cam_offset_y, zoom)

            for e in ellensegek:
                e.rajzol(screen, cam_offset_x, cam_offset_y, zoom)

            fegyverek.rajzol(screen, cam_offset_x, cam_offset_y, hajo.poz, zoom)

            if not (ui.ai_mod and ui.ai_elerheto):
                irany_poz = pygame.mouse.get_pos()
            hajo.rajzol(screen, cam_offset_x, cam_offset_y, irany_poz, zoom)

        ui.rajzol(screen)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
