import pygame
from sprite_entitasok import Lovedek, XpTargy


class FegyverKezelo:
    def __init__(self):
        self.projektil_cooldown = 1000
        self.utolso_projektil = 0
        self.lovedekek = []
        self.xp_targyak = []

        self.aoe_cooldown = 3000
        self.utolso_aoe = 0
        self.aoe_sugar = 120
        self.aoe_aktiv_kockak = 0

        self.dupla_loves = False
        self.loves_sebesseg_bonus = 0

    def frissit(self, aktualis_ido, dt, hajo_poz, ellensegek, ui, akadalyok=None):
        if self.aoe_aktiv_kockak > 0:
            self.aoe_aktiv_kockak -= 1

        if aktualis_ido - self.utolso_projektil >= self.projektil_cooldown and ellensegek:
            legkozelebbi = min(ellensegek, key=lambda e: hajo_poz.distance_to(e.poz))
            irany = legkozelebbi.poz - hajo_poz

            if irany.length() > 0:
                irany_norm = irany.normalize()
                loves_seb = 600 + self.loves_sebesseg_bonus
                if self.dupla_loves:
                    perp = pygame.math.Vector2(-irany_norm.y, irany_norm.x) * 12
                    self.lovedekek.append(Lovedek(hajo_poz + perp, irany_norm, loves_seb))
                    self.lovedekek.append(Lovedek(hajo_poz - perp, irany_norm, loves_seb))
                else:
                    self.lovedekek.append(Lovedek(hajo_poz, irany_norm, loves_seb))
            self.utolso_projektil = aktualis_ido

        if aktualis_ido - self.utolso_aoe >= self.aoe_cooldown:
            self.aoe_aktiv_kockak = 15
            self.utolso_aoe = aktualis_ido

            for e in ellensegek[:]:
                if hajo_poz.distance_to(e.poz) <= self.aoe_sugar:
                    ellensegek.remove(e)
                    ui.kill_count += 1
                    self.xp_targyak.append(XpTargy(e.poz))

        for lov in self.lovedekek[:]:
            lov.mozog(dt)
            talalat = False

            for e in ellensegek[:]:
                if lov.get_rect().colliderect(e.get_rect()):
                    talalat = True
                    ellensegek.remove(e)
                    ui.kill_count += 1
                    self.xp_targyak.append(XpTargy(e.poz))
                    break

            if not talalat and akadalyok:
                for ak in akadalyok:
                    if lov.get_rect().colliderect(ak.get_rect()):
                        talalat = True
                        break

            if talalat or lov.poz.distance_to(hajo_poz) > 1000:
                self.lovedekek.remove(lov)

    def rajzol(self, kepernyo, cam_x, cam_y, hajo_poz, zoom=1.0):
        for lov in self.lovedekek:
            lov.rajzol(kepernyo, cam_x, cam_y, zoom)

        if self.aoe_aktiv_kockak > 0:
            kepernyo_x = round((hajo_poz.x - cam_x) * zoom)
            kepernyo_y = round((hajo_poz.y - cam_y) * zoom)
            sugar = max(1, round(self.aoe_sugar * zoom))
            vastagsag = max(2, round(3 * zoom))
            pygame.draw.circle(kepernyo, (100, 200, 255), (kepernyo_x, kepernyo_y), sugar, vastagsag)
