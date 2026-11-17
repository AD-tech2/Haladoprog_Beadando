import pygame
import math
import random
from eroforrasok import asset
from functools import lru_cache


@lru_cache(maxsize=64)
def sprite_kep(utvonal, meret):
    kep = pygame.image.load(utvonal).convert_alpha()
    arany = min(meret / kep.get_width(), meret / kep.get_height())
    celmeret = (max(1, round(kep.get_width() * arany)),
                max(1, round(kep.get_height() * arany)))
    return pygame.transform.smoothscale(kep, celmeret)


class XpTargy:
    """A legyőzött ellenfél helyén maradó, érintéssel felvehető XP."""
    _kep = None

    def __init__(self, poz, ertek=30):
        self.poz = pygame.math.Vector2(poz)
        self.ertek = ertek
        if XpTargy._kep is None:
            XpTargy._kep = sprite_kep(asset("xp.png"), 20)

    def get_rect(self):
        return self._kep.get_rect(center=(round(self.poz.x), round(self.poz.y)))

    def rajzol(self, kepernyo, cam_x, cam_y):
        rect = self._kep.get_rect(center=(round(self.poz.x - cam_x), round(self.poz.y - cam_y)))
        kepernyo.blit(self._kep, rect)


class Hajo:
    def __init__(self):
        self.poz = pygame.math.Vector2(0, 0)
        self.sebesseg = 180
        self.meret = 40

        self.eredeti_kep = sprite_kep(asset("urhajo1.png"), self.meret)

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

    def rajzol(self, kepernyo, cam_x, cam_y, eger_poz):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y

        dx, dy = eger_poz[0] - kepernyo_x, eger_poz[1] - kepernyo_y
        szog = math.degrees(math.atan2(-dy, dx)) - 90

        forgatott_kep = pygame.transform.rotozoom(self.eredeti_kep, szog, 1)
        rect = forgatott_kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(forgatott_kep, rect.topleft)


class Ellenseg:
    def __init__(self, x, y):
        self.poz = pygame.math.Vector2(x, y)
        self.sebesseg = 150
        self.meret = 30

        self.kep = sprite_kep(asset("alien1.png"), self.meret)

    def mozog(self, cel_poz, dt):
        irany = cel_poz - self.poz
        if irany.length() > 0:
            self.poz += irany.normalize() * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret / 2, self.poz.y - self.meret / 2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y
        rect = self.kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(self.kep, rect.topleft)


AKADALY_TIPUSOK = [
    {"kep": asset("aszteroida.png"),  "meret": 52, "forgatas": True},
    {"kep": asset("aszteroida2.png"), "meret": 68, "forgatas": True},
    {"kep": asset("urszemetke.png"),  "meret": 42, "forgatas": True},
    {"kep": asset("gazfelho.png"),    "meret": 80, "forgatas": False},
]


class Akadaly:
    _kepek = {}

    @classmethod
    def _get_kep(cls, tipus):
        key = (tipus["kep"], tipus["meret"])
        if key not in cls._kepek:
            kep = sprite_kep(tipus["kep"], tipus["meret"])
            cls._kepek[key] = kep
        return cls._kepek[key]

    def __init__(self, x, y, rng=random):
        self.poz = pygame.math.Vector2(x, y)
        self.tipus = rng.choice(AKADALY_TIPUSOK)
        self.meret = self.tipus["meret"]
        self.eredeti_kep = Akadaly._get_kep(self.tipus)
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

    def rajzol(self, kepernyo, cam_x, cam_y):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y
        if self.tipus["forgatas"]:
            forgatott = pygame.transform.rotozoom(self.eredeti_kep, self.forgatas_szog, 1)
            forgatott = forgatott.copy()
            forgatott.set_alpha(int(self.alpha))
            rect = forgatott.get_rect(center=(kepernyo_x, kepernyo_y))
            kepernyo.blit(forgatott, rect.topleft)
        else:
            kep = self.eredeti_kep.copy()
            kep.set_alpha(int(self.alpha))
            rect = kep.get_rect(center=(kepernyo_x, kepernyo_y))
            kepernyo.blit(kep, rect.topleft)


class Lovedek:
    def __init__(self, indulo_poz, irany_vektor, sebesseg=600):
        self.poz = pygame.math.Vector2(indulo_poz)
        self.irany = irany_vektor
        self.sebesseg = sebesseg
        self.meret = 10

        self.kep = sprite_kep(asset("laser.png"), self.meret)
        szog = math.degrees(math.atan2(-self.irany.y, self.irany.x))
        self.kep = pygame.transform.rotozoom(self.kep, szog, 1)

    def mozog(self, dt):
        self.poz += self.irany * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret / 2, self.poz.y - self.meret / 2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y
        rect = self.kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(self.kep, rect.topleft)
