"""Futtatás: python -m unittest discover -s tests -v"""
import os
import random
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))

import pygame
from fegyver_motor import FegyverKezelo
from sprite_entitasok import Ellenseg, Hajo, Lovedek
from ui_motor import JatekAllapot
from upgrades import alkalmaz_upgrade, sorsol_upgradek


class JatekmenetTeszt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((800, 600))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.ui = JatekAllapot(800, 600)
        self.ui.reset()
        self.fegyver = FegyverKezelo()

    def test_aoe_xp_a_foldon_marad(self):
        ellenfelek = [Ellenseg(30, 0), Ellenseg(60, 0)]
        self.fegyver.projektil_cooldown = 99999
        self.fegyver.frissit(3000, 0, pygame.Vector2(), ellenfelek, self.ui)
        self.assertEqual(ellenfelek, [])
        self.assertEqual(self.ui.kill_count, 2)
        self.assertEqual(self.ui.xp, 0)
        self.assertEqual(len(self.fegyver.xp_targyak), 2)
        xp = self.fegyver.xp_targyak[0]
        self.assertEqual(xp.poz, pygame.Vector2(30, 0))
        hajo = Hajo()
        self.assertFalse(hajo.get_rect().colliderect(self.fegyver.xp_targyak[1].get_rect()))
        hajo.poz = xp.poz.copy()
        self.assertTrue(hajo.get_rect().colliderect(xp.get_rect()))
        self.ui.xp_szorzo = 2
        self.ui.add_xp(xp.ertek)
        self.assertEqual(self.ui.xp, 60)

    def test_lovedek_is_xp_targyat_ad(self):
        ellenfelek = [Ellenseg(100, 0)]
        self.fegyver.lovedekek.append(Lovedek(pygame.Vector2(100, 0), pygame.Vector2(1, 0)))
        self.fegyver.frissit(0, 0, pygame.Vector2(), ellenfelek, self.ui)
        self.assertEqual(len(self.fegyver.xp_targyak), 1)
        self.assertEqual(self.ui.xp, 0)
        self.assertEqual(ellenfelek, [])

    def test_dupla_loves_csak_egyszer_es_menetenkent(self):
        alkalmaz_upgrade("dupla_loves", None, self.fegyver, self.ui)
        for seed in range(100):
            ajanlat = sorsol_upgradek(self.fegyver, rng=random.Random(seed))
            ids = [u["id"] for u in ajanlat]
            self.assertNotIn("dupla_loves", ids)
            self.assertEqual(len(set(ids)), 3)
        uj_menet = sorsol_upgradek(FegyverKezelo(), darab=10)
        self.assertIn("dupla_loves", [u["id"] for u in uj_menet])

    def test_ritka_sorsolasi_sulyok(self):
        class SulyEllenor:
            def choices(inner, elemek, weights, k):
                for elem, suly in zip(elemek, weights):
                    self.assertEqual(suly, 1 if elem["id"] in ("dupla_loves", "xp_szorzo") else 5)
                return [elemek[0]]
        self.assertEqual(len(sorsol_upgradek(self.fegyver, rng=SulyEllenor())), 3)

    def test_tobbszoros_szintlepes_es_halal(self):
        self.ui.add_xp(300)
        self.ui.set_upgradek([{"id": "hp_teli"}])
        self.ui.kattintas_kezeles(self.ui.cards[0].center)
        self.assertEqual(self.ui.level, 2)
        self.assertEqual(self.ui.state, "LEVEL_UP")
        self.ui.set_upgradek([{"id": "hp_teli"}])
        self.ui.kattintas_kezeles(self.ui.cards[0].center)
        self.assertEqual(self.ui.level, 3)
        self.assertEqual(self.ui.state, "PLAYING")
        self.ui.sebzodik(1000)
        self.ui.add_xp(1000)
        self.assertEqual(self.ui.state, "GAME_OVER")


if __name__ == "__main__":
    unittest.main()
