"""Futtatás: python -m unittest discover -s tests -v"""
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))

import pygame
from ai_jatekos import (
    AIKezelo,
    HF_REPO_ID,
    REGI_OBS_MERET,
    SIM_H,
    SIM_W,
    TanitasNaplo,
    VoidSwarmEnv,
    XP_JUTALOM,
    XP_OBS_MERET,
    _ervenyes_hf_repo,
    megfigyeles,
)
from fegyver_motor import FegyverKezelo
from jatek_beallitasok import MIN_ABLAK_MERET, REFERENCIA_MERET, kamera_eltolas, kezdo_ablak_meret, vilag_zoom
from sprite_entitasok import Akadaly, Ellenseg, Hajo, Lovedek, XpTargy
from ui_motor import JatekAllapot
from upgrades import UPGRADES, alkalmaz_upgrade, sorsol_upgradek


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

    def test_fegyver_es_xp_fejlesztesek(self):
        self.assertEqual(self.fegyver.projektil_cooldown, 1000)
        alkalmaz_upgrade("tuzgyorsasag", None, self.fegyver, self.ui)
        self.assertEqual(self.fegyver.projektil_cooldown, 900)
        for _ in range(20):
            alkalmaz_upgrade("tuzgyorsasag", None, self.fegyver, self.ui)
        self.assertEqual(self.fegyver.projektil_cooldown, 150)

        alkalmaz_upgrade("xp_szorzo", None, self.fegyver, self.ui)
        self.assertAlmostEqual(self.ui.xp_szorzo, 1.5)
        self.ui.add_xp(30)
        self.assertIsInstance(self.ui.xp, int)
        self.assertEqual(self.ui.xp, 45)

    def test_reszponziv_ui_elrendezes(self):
        felbontasok = [(800, 500), (1280, 720), (1366, 768), (1920, 1080), (2560, 1440)]
        for w, h in felbontasok:
            self.ui.atmeretezes(w, h)
            kepernyo = pygame.Rect(0, 0, w, h)
            for rect in (
                self.ui.btn_start,
                self.ui.btn_ai,
                self.ui.btn_restart,
                self.ui.btn_restart_ai,
                self.ui.btn_hud_ai,
                *self.ui.cards,
            ):
                self.assertTrue(kepernyo.contains(rect), f"{rect} kilóg: {(w, h)}")

            self.assertLess(self.ui._hud_hp_rect.right, self.ui.btn_hud_ai.left)
            self.assertLess(self.ui.cards[0].right, self.ui.cards[1].left)
            self.assertLess(self.ui.cards[1].right, self.ui.cards[2].left)
            self.assertGreater(
                self.ui.cards[0].top - round(88 * self.ui.skala),
                self.ui._hud_hp_rect.bottom,
            )

    def test_kamera_es_zoom(self):
        self.assertAlmostEqual(vilag_zoom(1600, 900), 1.0)
        self.assertAlmostEqual(vilag_zoom(800, 500), 0.5)
        hajo_poz = pygame.Vector2(100, -50)
        zoom = vilag_zoom(1280, 720)
        cam_x, cam_y, vis_w, vis_h = kamera_eltolas(hajo_poz, 1280, 720, zoom)
        self.assertAlmostEqual((hajo_poz.x - cam_x) * zoom, 640.0)
        self.assertAlmostEqual((hajo_poz.y - cam_y) * zoom, 360.0)
        self.assertAlmostEqual(vis_w * zoom, 1280.0)
        self.assertAlmostEqual(vis_h * zoom, 720.0)
        kw, kh = kezdo_ablak_meret()
        self.assertGreaterEqual(kw, MIN_ABLAK_MERET[0])
        self.assertGreaterEqual(kh, MIN_ABLAK_MERET[1])

    def test_aoe_szunet_alatt_nem_fogy(self):
        surf = pygame.Surface((800, 600))
        self.fegyver.frissit(3000, 0, pygame.Vector2(), [], self.ui)
        self.assertEqual(self.fegyver.aoe_aktiv_kockak, 15)
        for _ in range(5):
            self.fegyver.rajzol(surf, 0, 0, pygame.Vector2(), zoom=1.0)
        self.assertEqual(self.fegyver.aoe_aktiv_kockak, 15)
        self.fegyver.frissit(3016, 0.016, pygame.Vector2(), [], self.ui)
        self.assertEqual(self.fegyver.aoe_aktiv_kockak, 14)

    def test_ai_kezelo_betolt_es_zoom_dont(self):
        ai = AIKezelo()
        self.assertTrue(ai.van_modell())
        hajo = Hajo()
        ellenfelek = [Ellenseg(100, 0)]
        mx, my, cel_1x = ai.dont(hajo, ellenfelek, self.fegyver, self.ui, -800, -450, zoom=1.0)
        _, _, cel_2x = ai.dont(hajo, ellenfelek, self.fegyver, self.ui, -800, -450, zoom=2.0)
        self.assertIn(mx, (-1, 0, 1))
        self.assertIn(my, (-1, 0, 1))
        self.assertAlmostEqual(cel_2x[0], cel_1x[0] * 2.0)
        self.assertAlmostEqual(cel_2x[1], cel_1x[1] * 2.0)

        _, _, cel_ures = ai.dont(hajo, [], self.fegyver, self.ui, -400, -300, zoom=0.5)
        self.assertEqual(len(cel_ures), 2)

        mx_ak, my_ak, _ = ai.dont(
            hajo, ellenfelek, self.fegyver, self.ui, -800, -450, zoom=1.0,
            akadalyok=[Akadaly(80, 0)],
        )
        self.assertIn(mx_ak, (-1, 0, 1))
        self.assertIn(my_ak, (-1, 0, 1))

    def test_megfigyeles_akadalyok_es_kompatibilitas(self):
        hajo = Hajo()
        ak_kozel = Akadaly(120, 0)
        ak_kozel.meret = 60
        ak_tavol = Akadaly(900, 0)
        ak_halott = Akadaly(50, 0)
        ak_halott.alpha = 0
        self.fegyver.xp_targyak.append(XpTargy((150, -60)))

        obs_21 = megfigyeles(hajo, [], self.fegyver, self.ui, 0, xp_adatok=False, akadaly_adatok=False)
        obs_24 = megfigyeles(hajo, [], self.fegyver, self.ui, 0, xp_adatok=True, akadaly_adatok=False)
        obs_33 = megfigyeles(
            hajo, [], self.fegyver, self.ui, 0,
            xp_adatok=True, akadalyok=[ak_kozel, ak_tavol, ak_halott], akadaly_adatok=True,
        )

        self.assertEqual(obs_21.shape, (REGI_OBS_MERET,))
        self.assertEqual(obs_24.shape, (XP_OBS_MERET,))
        self.assertEqual(obs_33.shape, (VoidSwarmEnv._OBS_SIZE,))
        self.assertEqual(obs_33[:REGI_OBS_MERET].tolist(), obs_21.tolist())
        self.assertEqual(obs_33[:XP_OBS_MERET].tolist(), obs_24.tolist())
        self.assertAlmostEqual(float(obs_33[XP_OBS_MERET]), 120 / 600, places=5)
        self.assertAlmostEqual(float(obs_33[XP_OBS_MERET + 2]), 0.6, places=5)
        self.assertEqual(obs_33[XP_OBS_MERET + 3:].tolist(), [0.0] * 6)

    def test_ai_kezelo_hianyzo_modell_es_hf_ellenorzes(self):
        hianyzo = AIKezelo("nem_letezo_modell_xyz")
        self.assertFalse(hianyzo.van_modell())
        obs = hianyzo.szamits_obs(Hajo(), [], self.fegyver, self.ui, akadalyok=[Akadaly(10, 10)])
        self.assertEqual(obs.shape, (VoidSwarmEnv._OBS_SIZE,))
        self.assertTrue(all(x == 0.0 for x in obs))

        self.assertFalse(_ervenyes_hf_repo(None))
        self.assertFalse(_ervenyes_hf_repo(HF_REPO_ID))
        self.assertFalse(_ervenyes_hf_repo("hibas_nev"))
        self.assertTrue(_ervenyes_hf_repo("pelda/void-swarm-ppo"))

    def test_szimulacio_gyogyulas_xp_szunet_es_naplo(self):
        self.assertEqual((SIM_W, SIM_H), REFERENCIA_MERET)
        env = VoidSwarmEnv(render_mode=None)
        try:
            env.reset(seed=7)
            env.sim.hp = 50
            env.sim.xp = 90
            env.fegyverek.utolso_aoe = 10000
            env.fegyverek.xp_targyak = [XpTargy((0, 0), 30), XpTargy((0, 0), 30)]

            hp_teli = next(u for u in UPGRADES if u["id"] == "hp_teli")
            with patch("ai_jatekos.sorsol_upgradek", return_value=[hp_teli]):
                _, jutalom, term, trunc, info = env.step(0)

            self.assertFalse(term)
            self.assertFalse(trunc)
            self.assertEqual(env.sim.level, 2)
            self.assertEqual(env.sim.hp, 100)
            self.assertEqual(len(env.fegyverek.xp_targyak), 1)
            self.assertEqual(info["felvett_xp_targyak"], 1)
            self.assertAlmostEqual(jutalom, 0.01 + XP_JUTALOM, places=4)
        finally:
            env.close()

        with tempfile.TemporaryDirectory() as tmpdir:
            naplo = TanitasNaplo(naplo_ut=str(Path(tmpdir) / "naplo.json"), mentesi_gyak=999999)
            naplo.n_calls = 1
            naplo.locals = {
                "infos": [
                    {"episode": {"l": 100, "r": 12.5}, "felvett_xp_targyak": 3},
                    {"episode": {"l": 200, "r": 25.0}, "felvett_xp_targyak": 7},
                ]
            }
            naplo._on_step()
            self.assertEqual(len(naplo.epizodok), 2)
            self.assertEqual(naplo.epizodok[1]["felvett_xp_targyak"], 7)

    def test_ai_human_render_hatterrel(self):
        env = VoidSwarmEnv(render_mode="human")
        try:
            env.reset(seed=1)
            env.step(1)
            env.render()
        finally:
            env.close()
            pygame.display.set_mode((800, 600))


if __name__ == "__main__":
    unittest.main()
