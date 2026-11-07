import pygame
import random

class Hajo:
    def __init__(self):
        self.poz = pygame.math.Vector2(0, 0)
        self.sebesseg = 300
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
        return pygame.Rect(self.poz.x, self.poz.y, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        pygame.draw.rect(kepernyo, (0, 255, 255), (self.poz.x - cam_x, self.poz.y - cam_y, self.meret, self.meret))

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
        return pygame.Rect(self.poz.x, self.poz.y, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        pygame.draw.rect(kepernyo, (255, 50, 50), (self.poz.x - cam_x, self.poz.y - cam_y, self.meret, self.meret))

class Lovedek:
    def __init__(self, indulo_poz, irany_vektor):
        self.poz = pygame.math.Vector2(indulo_poz)
        self.irany = irany_vektor
        self.sebesseg = 600
        self.meret = 10
        self.indulo_poz = pygame.math.Vector2(indulo_poz)

    def mozog(self, dt):
        self.poz += self.irany * self.sebesseg * dt

    def get_rect(self):
        return pygame.Rect(self.poz.x, self.poz.y, self.meret, self.meret)

    def rajzol(self, kepernyo, cam_x, cam_y):
        pygame.draw.rect(kepernyo, (255, 255, 0), (self.poz.x - cam_x, self.poz.y - cam_y, self.meret, self.meret))