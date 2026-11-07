import pygame
import math

class Hajo:
    def __init__(self):
        self.poz = pygame.math.Vector2(0, 0)
        self.sebesseg = 300
        self.meret = 40
        
        # SPRITE (KÉP) LÉTREHOZÁSA
        self.eredeti_kep = pygame.image.load("../assets/urhajo1.png").convert_alpha()
        self.eredeti_kep = pygame.transform.scale(self.eredeti_kep, (self.meret, self.meret))

    def mozog(self, gombok, dt):
        move = pygame.math.Vector2(0, 0)
        if gombok[pygame.K_w]: move.y -= 1
        if gombok[pygame.K_s]: move.y += 1
        if gombok[pygame.K_a]: move.x -= 1
        if gombok[pygame.K_d]: move.x += 1

        if move.length() > 0:
            self.poz += move.normalize() * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret/2, self.poz.y - self.meret/2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y, eger_poz):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y

        # Szög kiszámítása az egér felé
        dx, dy = eger_poz[0] - kepernyo_x, eger_poz[1] - kepernyo_y
        szog = math.degrees(math.atan2(-dy, dx)) - 90

        # Kép elforgatása és kirajzolása (blit)
        forgatott_kep = pygame.transform.rotate(self.eredeti_kep, szog)
        rect = forgatott_kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(forgatott_kep, rect.topleft)

class Ellenseg:
    def __init__(self, x, y):
        self.poz = pygame.math.Vector2(x, y)
        self.sebesseg = 150
        self.meret = 30
        
        self.kep = pygame.image.load("../assets/alien1.png").convert_alpha()
        self.kep = pygame.transform.scale(self.kep, (self.meret, self.meret))

    def mozog(self, cel_poz, dt):
        irany = cel_poz - self.poz
        if irany.length() > 0:
            self.poz += irany.normalize() * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret/2, self.poz.y - self.meret/2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y
        rect = self.kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(self.kep, rect.topleft)

class Lovedek:
    def __init__(self, indulo_poz, irany_vektor):
        self.poz = pygame.math.Vector2(indulo_poz)
        self.irany = irany_vektor
        self.sebesseg = 600
        self.meret = 10
        
        self.kep = pygame.image.load("../assets/laser.png").convert_alpha()
        self.kep = pygame.transform.scale(self.kep, (self.meret, self.meret))

    def mozog(self, dt):
        self.poz += self.irany * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x - self.meret/2, self.poz.y - self.meret/2, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        kepernyo_x = self.poz.x - cam_x
        kepernyo_y = self.poz.y - cam_y
        rect = self.kep.get_rect(center=(kepernyo_x, kepernyo_y))
        kepernyo.blit(self.kep, rect.topleft)