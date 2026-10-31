import sys
import time

import pygame


WIDTH, HEIGHT = 1000, 650
MAX_HP = 100
XP_TO_LEVEL = 100

BACKGROUND = (20, 24, 35)
PANEL = (35, 42, 59)
TEXT = (239, 243, 255)
MUTED = (164, 177, 204)
HP_COLOR = (220, 76, 91)
XP_COLOR = (84, 155, 255)
ACCENT = (250, 196, 78)


class RPGUITest:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("RPG UI teszt")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 22)
        self.small_font = pygame.font.SysFont("arial", 17)
        self.title_font = pygame.font.SysFont("arial", 48, bold=True)

        self.state = "start"  # start, playing, game_over
        self.paused = False
        self.max_hp = MAX_HP
        self.hp = self.max_hp
        self.xp = 0
        self.level = 1
        self.start_time = 0.0
        self.elapsed_before_pause = 0.0
        self.card_rects: list[pygame.Rect] = []
        self.selected_abilities: list[str] = []
        self.abilities = [
            ("Tűzgolyó", "+25% lövedéksebzés", (232, 96, 79)),
            ("Vértezet", "+20 maximális HP", (75, 153, 229)),
            ("Villámgyors", "+15% támadási sebesség", (236, 190, 65)),
        ]