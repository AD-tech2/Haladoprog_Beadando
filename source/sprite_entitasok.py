import pygame
import math
import random
from eroforrasok import asset
from functools import lru_cache


@lru_cache(maxsize=128)
def sprite_kep(utvonal, meret):
    kep = pygame.image.load(utvonal).convert_alpha()
    arany = min(meret / kep.get_width(), meret / kep.get_height())
    celmeret = (max(1, round(kep.get_width() * arany)),
                max(1, round(kep.get_height() * arany)))
    return pygame.transform.smoothscale(kep, celmeret)


@lru_cache(maxsize=16)
def hatter_kep(utvonal, zoom_szazalek):
    kep = pygame.image.load(utvonal).convert()
    skala = max(0.1, zoom_szazalek / 100.0)
    if zoom_szazalek == 100:
        return kep
    celmeret = (max(1, round(kep.get_width() * skala)),
                max(1, round(kep.get_height() * skala)))
    return pygame.transform.smoothscale(kep, celmeret)


class XpTargy:
    """A legyőzött ellenfél helyén maradó, érintéssel felvehető XP."""

    def __init__(self, poz, ertek=30):
        self.poz = pygame.math.Vector2(poz)
        self.ertek = ertek
        self.meret = 20

    def get_rect(self):
        return pygame.Rect(round(self.poz.x - 10), round(self.poz.y - 10), self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y, zoom=1.0):
        meret_px = max(4, round(self.meret * zoom))
        kep = sprite_kep(asset("xp.png"), meret_px)
        sx = round((self.poz.x - cam_x) * zoom)
        sy = round((self.poz.y - cam_y) * zoom)
        rect = kep.get_rect(center=(sx, sy))
        kepernyo.blit(kep, rect)


class Hajo:
    def __init__(self):
        self.poz = pygame.math.Vector2(0, 0)
        self.sebesseg = 180
        self.meret = 40

    def mozog(self, gombok, dt):
        move = pygame.math.Vector2(0, 0)
        if gombok[pygame.K_w]: move.y -= 1
        if gombok[pygame.K_s]: move.y += 1
        if gombok[pygame.K_a]: move.x -= 1
        if gombok[pygame.K_d]: move.x += 1

        if move.length() > 0:
            self.poz += move.normalize() * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret / 2, self.poz.y - self.meret / 2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y, eger_poz, zoom=1.0):
        kepernyo_x = (self.poz.x - cam_x) * zoom
        kepernyo_y = (self.poz.y - cam_y) * zoom

        dx, dy = eger_poz[0] - kepernyo_x, eger_poz[1] - kepernyo_y
        szog = math.degrees(math.atan2(-dy, dx)) - 90

        meret_px = max(4, round(self.meret * zoom))
        alap = sprite_kep(asset("urhajo1.png"), meret_px)
        forgatott_kep = pygame.transform.rotozoom(alap, szog, 1)
        rect = forgatott_kep.get_rect(center=(round(kepernyo_x), round(kepernyo_y)))
        kepernyo.blit(forgatott_kep, rect.topleft)


class Ellenseg:
    def __init__(self, x, y):
        self.poz = pygame.math.Vector2(x, y)
        self.sebesseg = 150
        self.meret = 30

    def mozog(self, cel_poz, dt):
        irany = cel_poz - self.poz
        if irany.length() > 0:
            self.poz += irany.normalize() * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret / 2, self.poz.y - self.meret / 2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y, zoom=1.0):
        kepernyo_x = round((self.poz.x - cam_x) * zoom)
        kepernyo_y = round((self.poz.y - cam_y) * zoom)
        meret_px = max(4, round(self.meret * zoom))
        kep = sprite_kep(asset("alien1.png"), meret_px)
        rect = kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(kep, rect.topleft)


AKADALY_TIPUSOK = [
    {"kep": asset("aszteroida.png"),  "meret": 52, "forgatas": True},
    {"kep": asset("aszteroida2.png"), "meret": 68, "forgatas": True},
    {"kep": asset("urszemetke.png"),  "meret": 42, "forgatas": True},
    {"kep": asset("gazfelho.png"),    "meret": 80, "forgatas": False},
]


class Akadaly:
    def __init__(self, x, y, rng=random):
        self.poz = pygame.math.Vector2(x, y)
        self.tipus = rng.choice(AKADALY_TIPUSOK)
        self.meret = self.tipus["meret"]
        self.forgatas_szog = rng.uniform(0, 360)
        self.forgatas_sebesseg = rng.uniform(-40, 40) if self.tipus["forgatas"] else 0
        self.alpha = 255
        self.halvanyas = False

    def halvanyt(self):
        self.halvanyas = True

    def frissit(self, dt):
        self.forgatas_szog += self.forgatas_sebesseg * dt
        if self.halvanyas:
            self.alpha = max(0, self.alpha - 180 * dt)

    def elo(self):
        return self.alpha > 0

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret / 2, self.poz.y - self.meret / 2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y, zoom=1.0):
        kepernyo_x = round((self.poz.x - cam_x) * zoom)
        kepernyo_y = round((self.poz.y - cam_y) * zoom)
        meret_px = max(4, round(self.meret * zoom))
        alap = sprite_kep(self.tipus["kep"], meret_px)

        if self.tipus["forgatas"]:
            kep = pygame.transform.rotozoom(alap, self.forgatas_szog, 1)
            if self.alpha < 255:
                kep.set_alpha(int(self.alpha))
        elif self.alpha < 255:
            kep = alap.copy()
            kep.set_alpha(int(self.alpha))
        else:
            kep = alap

        rect = kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(kep, rect.topleft)


class Lovedek:
    def __init__(self, indulo_poz, irany_vektor, sebesseg=600):
        self.poz = pygame.math.Vector2(indulo_poz)
        self.irany = irany_vektor
        self.sebesseg = sebesseg
        self.meret = 10
        self.szog = math.degrees(math.atan2(-self.irany.y, self.irany.x))
        self._utolso_meret_px = None
        self._forgatott_kep = None

    def mozog(self, dt):
        self.poz += self.irany * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret / 2, self.poz.y - self.meret / 2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y, zoom=1.0):
        meret_px = max(4, round(self.meret * zoom))
        if meret_px != self._utolso_meret_px:
            alap = sprite_kep(asset("laser.png"), meret_px)
            self._forgatott_kep = pygame.transform.rotozoom(alap, self.szog, 1)
            self._utolso_meret_px = meret_px

        kepernyo_x = round((self.poz.x - cam_x) * zoom)
        kepernyo_y = round((self.poz.y - cam_y) * zoom)
        rect = self._forgatott_kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(self._forgatott_kep, rect.topleft)
