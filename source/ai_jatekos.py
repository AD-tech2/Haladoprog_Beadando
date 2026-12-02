import os
import sys
import json
import time
import random
from pathlib import Path
import numpy as np
import pygame
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eroforrasok import asset
from sprite_entitasok import Hajo, Ellenseg, Akadaly, hatter_kep
from fegyver_motor import FegyverKezelo
from upgrades import sorsol_upgradek, alkalmaz_upgrade
from jatek_beallitasok import (
    JATEKIDO_MP,
    MIN_ABLAK_MERET,
    REFERENCIA_MERET,
    SZIMULACIO_FPS,
    ablak_letrehoz,
    kamera_eltolas,
    kezdo_ablak_meret,
    vilag_zoom,
)

FORRAS_MAPPA    = Path(__file__).resolve().parent
NAPLO_FAJL      = str(FORRAS_MAPPA / "tanitas_naplo_xp.json")
MODEL_FAJL      = str(FORRAS_MAPPA / "void_swarm_ppo_xp")
REGI_MODEL_FAJL = str(FORRAS_MAPPA / "void_swarm_ppo")
HF_REPO_ID      = "felhasznalo/void-swarm-ppo"
N_ELLENSEG_OBS  = 6
N_AKADALY_OBS   = 3
MAX_DIST        = 1200.0
SIM_W, SIM_H    = REFERENCIA_MERET
MS_PER_STEP     = 1000.0 / SZIMULACIO_FPS
MAX_LEPESEK_EP  = JATEKIDO_MP * SZIMULACIO_FPS
REGI_OBS_MERET  = 1 + N_ELLENSEG_OBS * 3 + 2
XP_OBS_MERET    = REGI_OBS_MERET + 3
AKADALY_OBS_MERET = N_AKADALY_OBS * 3
XP_LATOTAV      = 600.0
AKADALY_LATOTAV = 600.0
XP_JUTALOM      = 4.0
XP_KOZELEDES    = 0.04


AKCIO_VEKTOROK = {
    0: ( 0,  0), 1: ( 0, -1), 2: ( 0,  1),
    3: (-1,  0), 4: ( 1,  0), 5: (-1, -1),
    6: ( 1, -1), 7: (-1,  1), 8: ( 1,  1),
}


def legkozelebbi_xp(poz, targyak):
    targy = min(targyak, key=lambda xp: poz.distance_squared_to(xp.poz), default=None)
    if targy is None or poz.distance_squared_to(targy.poz) > XP_LATOTAV ** 2:
        return None
    return targy


def kozeli_akadalyok(poz, akadalyok):
    hatar_negyzet = AKADALY_LATOTAV ** 2
    kozeliek = [
        ak for ak in (akadalyok or ())
        if ak.elo() and poz.distance_squared_to(ak.poz) <= hatar_negyzet
    ]
    kozeliek.sort(key=lambda ak: poz.distance_squared_to(ak.poz))
    return kozeliek[:N_AKADALY_OBS]


def megfigyeles(
    hajo,
    ellensegek,
    fegyverek,
    allapot,
    ido_ms,
    xp_adatok=True,
    akadalyok=None,
    akadaly_adatok=True,
):
    meret = (
        REGI_OBS_MERET
        + (3 if xp_adatok else 0)
        + (AKADALY_OBS_MERET if akadaly_adatok else 0)
    )
    v = np.zeros(meret, dtype=np.float32)
    v[0] = allapot.hp / max(1, allapot.max_hp)
    kozeliek = sorted(ellensegek, key=lambda e: hajo.poz.distance_squared_to(e.poz))
    for i, ellenseg in enumerate(kozeliek[:N_ELLENSEG_OBS]):
        rel = (ellenseg.poz - hajo.poz) / MAX_DIST
        kezdet = 1 + i * 3
        v[kezdet:kezdet + 3] = (rel.x, rel.y, rel.length())

    v[REGI_OBS_MERET - 2] = (ido_ms - fegyverek.utolso_aoe) / fegyverek.aoe_cooldown
    v[REGI_OBS_MERET - 1] = (ido_ms - fegyverek.utolso_projektil) / fegyverek.projektil_cooldown
    offset = REGI_OBS_MERET

    if xp_adatok:
        xp = legkozelebbi_xp(hajo.poz, fegyverek.xp_targyak)
        if xp is not None:
            rel = (xp.poz - hajo.poz) / XP_LATOTAV
            v[offset:offset + 3] = (rel.x, rel.y, 1.0)
        offset += 3

    if akadaly_adatok:
        for i, ak in enumerate(kozeli_akadalyok(hajo.poz, akadalyok)):
            rel = (ak.poz - hajo.poz) / AKADALY_LATOTAV
            kezdet = offset + i * 3
            v[kezdet:kezdet + 3] = (rel.x, rel.y, min(1.0, ak.meret / 100.0))

    return np.clip(v, -1, 1, out=v)


class GameSim:
    def __init__(self):
        self.reset()

    def reset(self):
        self.hp                = 100
        self.max_hp            = 100
        self.kill_count        = 0
        self.xp                = 0
        self.max_xp            = 100
        self.xp_szorzo         = 1
        self.sebzes_csokkentes = 0
        self.level             = 1
        self.done              = False

    def add_xp(self, v):
        self.xp += round(v * self.xp_szorzo)
        while self.xp >= self.max_xp:
            self.xp    -= self.max_xp
            self.max_xp = int(self.max_xp * 1.2)
            self.level += 1

    def sebzodik(self, v):
        self.hp -= max(1, v - self.sebzes_csokkentes)
        if self.hp <= 0:
            self.hp   = 0
            self.done = True


class VoidSwarmEnv(gym.Env):
    metadata  = {"render_modes": ["human"]}
    _OBS_SIZE = XP_OBS_MERET + AKADALY_OBS_MERET

    def __init__(self, render_mode=None):
        super().__init__()
        self.render_mode = render_mode

        self.observation_space = spaces.Box(
            low=-1.0, high=1.0, shape=(self._OBS_SIZE,), dtype=np.float32
        )
        self.action_space = spaces.Discrete(9)

        self.hajo       = None
        self.fegyverek  = None
        self.ellensegek = []
        self.akadalyok  = []
        self.sim        = GameSim()
        self.sim_time   = 0.0
        self.step_szam  = 0
        self._prev_kills = 0
        self.felvett_xp_targyak = 0
        self._screen    = None
        self._clock     = None
        self._font      = None
        self._fullscreen = False
        self._ablak_meret = None
        self._sajat_pygame = False
        self._rng       = random.Random()
        self._init_pygame()

    def _frissit_font(self):
        if self._screen is None:
            return
        w, h = self._screen.get_size()
        s = max(0.65, min(2.0, min(w / 1280, h / 720)))
        self._font = pygame.font.SysFont(None, max(20, round(28 * s)))

    def _init_pygame(self):
        if self.render_mode != "human":
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        if not pygame.get_init():
            pygame.init()
            self._sajat_pygame = True
        if self.render_mode == "human":
            self._ablak_meret = kezdo_ablak_meret()
            self._screen = ablak_letrehoz(self._ablak_meret, self._fullscreen)
            pygame.display.set_caption("Void Swarm – AI Játékos (F11: teljes képernyő)")
            self._clock  = pygame.time.Clock()
            self._frissit_font()
        elif pygame.display.get_surface() is None:
            pygame.display.set_mode((1, 1))

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self._rng.seed(seed)
        self.hajo      = Hajo()
        self.fegyverek = FegyverKezelo()
        self.ellensegek.clear()
        self.akadalyok.clear()
        self.sim.reset()
        self.sim_time    = 0.0
        self.step_szam   = 0
        self._prev_kills = 0
        self.felvett_xp_targyak = 0
        return self._obs(), {}

    def step(self, action):
        self.sim_time  += MS_PER_STEP
        self.step_szam += 1
        dt = MS_PER_STEP / 1000.0
        cel_xp = legkozelebbi_xp(self.hajo.poz, self.fegyverek.xp_targyak)
        if cel_xp is not None:
            xp_tav_elotte = self.hajo.poz.distance_to(cel_xp.poz)

        mx, my = AKCIO_VEKTOROK[int(action)]
        mozgas = pygame.math.Vector2(mx, my)
        if mozgas.length() > 0:
            self.hajo.poz += mozgas.normalize() * self.hajo.sebesseg * dt

        if self.step_szam % 30 == 0:
            self._spawn_ellenseg()
        if self.step_szam % 240 == 0:
            self._spawn_akadaly()

        prev_level = self.sim.level
        hp_elotte = self.sim.hp

        for e in self.ellensegek[:]:
            e.mozog(self.hajo.poz, dt)
            if self.hajo.get_rect().colliderect(e.get_rect()):
                self.sim.sebzodik(15)
                self.ellensegek.remove(e)
                if self.sim.done:
                    break
                continue
            for ak in self.akadalyok:
                if e.get_rect().colliderect(ak.get_rect()):
                    irany = e.poz - ak.poz
                    if irany.length() > 0:
                        e.poz += irany.normalize() * 60 * dt

        hp_vesztes = max(0, hp_elotte - self.sim.hp)

        for ak in self.akadalyok[:]:
            ak.frissit(dt)
            if not ak.elo():
                self.akadalyok.remove(ak)
                continue
            if self.hajo.get_rect().colliderect(ak.get_rect()):
                irany = self.hajo.poz - ak.poz
                if irany.length() > 0:
                    self.hajo.poz += irany.normalize() * 200 * dt

        felvett_targyak = 0
        xp_jutalom = 0.0
        if not self.sim.done:
            if cel_xp is not None:
                xp_tav_utana = min(XP_LATOTAV, self.hajo.poz.distance_to(cel_xp.poz))
                xp_jutalom = (xp_tav_elotte - xp_tav_utana) * XP_KOZELEDES
            self.fegyverek.frissit(
                int(self.sim_time), dt, self.hajo.poz,
                self.ellensegek, self.sim, self.akadalyok,
            )
            for xp in self.fegyverek.xp_targyak[:]:
                if self.hajo.get_rect().colliderect(xp.get_rect()):
                    self.fegyverek.xp_targyak.remove(xp)
                    felvett_targyak += 1
                    self.sim.add_xp(xp.ertek)
                    if prev_level < self.sim.level:
                        while prev_level < self.sim.level:
                            valasztott = sorsol_upgradek(self.fegyverek, rng=self._rng)[0]
                            alkalmaz_upgrade(valasztott["id"], self.hajo, self.fegyverek, self.sim)
                            prev_level += 1
                        break

        kills_delta  = self.sim.kill_count - self._prev_kills
        self.felvett_xp_targyak += felvett_targyak
        jutalom = 0.01 + kills_delta * 2.0 - hp_vesztes * 0.1
        jutalom += felvett_targyak * XP_JUTALOM + xp_jutalom
        if self.sim.done:
            jutalom -= 10.0

        self._prev_kills = self.sim.kill_count

        terminated = self.sim.done
        truncated  = self.step_szam >= MAX_LEPESEK_EP
        return self._obs(), jutalom, terminated, truncated, {
            "felvett_xp_targyak": self.felvett_xp_targyak,
        }

    def _obs(self):
        return megfigyeles(
            self.hajo,
            self.ellensegek,
            self.fegyverek,
            self.sim,
            int(self.sim_time),
            xp_adatok=True,
            akadalyok=self.akadalyok,
            akadaly_adatok=True,
        )

    def _spawn_ellenseg(self):
        cam_x, cam_y, vis_w, vis_h = kamera_eltolas(self.hajo.poz, SIM_W, SIM_H, 1.0)
        vw, vh = max(1, int(vis_w)), max(1, int(vis_h))
        side  = self._rng.randint(1, 4)
        if   side == 1: pos = (cam_x + self._rng.randint(0, vw), cam_y - 50)
        elif side == 2: pos = (cam_x + self._rng.randint(0, vw), cam_y + vh + 50)
        elif side == 3: pos = (cam_x - 50, cam_y + self._rng.randint(0, vh))
        else:           pos = (cam_x + vw + 50, cam_y + self._rng.randint(0, vh))
        self.ellensegek.append(Ellenseg(pos[0], pos[1]))

    def _spawn_akadaly(self):
        if len(self.akadalyok) >= 10:
            regi = next((a for a in self.akadalyok if not a.halvanyas), None)
            if regi is not None:
                regi.halvanyt()
        cam_x, cam_y, vis_w, vis_h = kamera_eltolas(self.hajo.poz, SIM_W, SIM_H, 1.0)
        self.akadalyok.append(Akadaly(
            cam_x + self._rng.randint(-200, int(vis_w) + 200),
            cam_y + self._rng.randint(-200, int(vis_h) + 200),
            rng=self._rng,
        ))

    def render(self):
        if self.render_mode != "human" or self._screen is None:
            return

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.close()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.close()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self._fullscreen = not self._fullscreen
                self._screen = ablak_letrehoz(self._ablak_meret, self._fullscreen)
                self._frissit_font()
            elif event.type == pygame.VIDEORESIZE and not self._fullscreen:
                uj_w = max(MIN_ABLAK_MERET[0], event.w)
                uj_h = max(MIN_ABLAK_MERET[1], event.h)
                self._ablak_meret = (uj_w, uj_h)
                if (uj_w, uj_h) != (event.w, event.h):
                    self._screen = ablak_letrehoz(self._ablak_meret, False)
                else:
                    self._screen = pygame.display.get_surface() or self._screen
                self._frissit_font()

        w, h = self._screen.get_size()
        zoom = vilag_zoom(w, h)
        cam_x, cam_y, _, _ = kamera_eltolas(self.hajo.poz, w, h, zoom)

        self._screen.fill((30, 30, 40))

        bg = hatter_kep(asset("hatter.jpg"), round(zoom * 100))
        bg_w, bg_h = bg.get_size()
        eltolas_x = round((-cam_x * zoom) % bg_w)
        eltolas_y = round((-cam_y * zoom) % bg_h)
        for x in range(eltolas_x - bg_w, w, bg_w):
            for y in range(eltolas_y - bg_h, h, bg_h):
                self._screen.blit(bg, (x, y))

        for ak in self.akadalyok:
            ak.rajzol(self._screen, cam_x, cam_y, zoom)
        for xp in self.fegyverek.xp_targyak:
            xp.rajzol(self._screen, cam_x, cam_y, zoom)
        for e in self.ellensegek:
            e.rajzol(self._screen, cam_x, cam_y, zoom)
        self.fegyverek.rajzol(self._screen, cam_x, cam_y, self.hajo.poz, zoom)

        if self.ellensegek:
            legkozelebbi = min(self.ellensegek, key=lambda e: self.hajo.poz.distance_to(e.poz))
            aim = ((legkozelebbi.poz.x - cam_x) * zoom, (legkozelebbi.poz.y - cam_y) * zoom)
        else:
            aim = (w // 2, 0)
        self.hajo.rajzol(self._screen, cam_x, cam_y, aim, zoom)

        hud1 = self._font.render(
            f"HP: {self.sim.hp}/{self.sim.max_hp}   Kill: {self.sim.kill_count}   Szint: {self.sim.level}",
            True, (255, 255, 255),
        )
        hud2 = self._font.render(
            f"Idő: {self.step_szam // SZIMULACIO_FPS}/{JATEKIDO_MP} s   Felvett XP-tárgyak: {self.felvett_xp_targyak}",
            True, (180, 220, 255),
        )
        ai_cimke = self._font.render("[ AI JÁTÉKOS ]", True, (255, 215, 0))
        self._screen.blit(hud1, (10, 10))
        self._screen.blit(hud2, (10, 10 + self._font.get_height() + 4))
        self._screen.blit(ai_cimke, (w - ai_cimke.get_width() - 10, 10))

        pygame.display.flip()
        if self._clock:
            self._clock.tick(60)

    def close(self):
        self._screen = None
        if self._sajat_pygame and pygame.get_init():
            pygame.quit()
            self._sajat_pygame = False


class TanitasNaplo(BaseCallback):
    def __init__(self, naplo_ut=NAPLO_FAJL, mentesi_gyak=5000, render=False):
        super().__init__()
        self.naplo_ut     = naplo_ut
        self.mentesi_gyak = mentesi_gyak
        self.render       = render
        self.epizodok     = []
        self.indulas      = time.time()

    def _on_step(self):
        if self.render:
            self.training_env.render()

        infos = self.locals.get("infos") or []
        for info in infos:
            if isinstance(info, dict) and "episode" in info:
                ep = info["episode"]
                self.epizodok.append({
                    "ep":      len(self.epizodok) + 1,
                    "lepesek": int(ep.get("l", 0)),
                    "jutalom": round(float(ep.get("r", 0.0)), 3),
                    "felvett_xp_targyak": int(info.get("felvett_xp_targyak", 0)),
                    "ido_mp":  round(time.time() - self.indulas, 1),
                })
                if len(self.epizodok) % 10 == 0:
                    utolso  = self.epizodok[-10:]
                    atl_jut = sum(e["jutalom"] for e in utolso) / len(utolso)
                    atl_lep = sum(e["lepesek"] for e in utolso) / len(utolso)
                    print(
                        f"[Ep {len(self.epizodok):>5}]"
                        f"  átl. jutalom: {atl_jut:>8.2f}"
                        f"  átl. lépés: {atl_lep:>7.0f}"
                        f"  ({round(time.time() - self.indulas, 0):.0f}s)"
                    )

        if self.n_calls > 0 and self.n_calls % self.mentesi_gyak == 0:
            self._mentes()
        return True

    def _on_training_end(self):
        self._mentes()

    def _mentes(self):
        osszes_lepes = self.num_timesteps if self.model is not None else self.n_calls
        adat = {
            "algoritmus":    "PPO",
            "indulas_unix":  round(self.indulas, 2),
            "osszes_lepes":  osszes_lepes,
            "epizod_szam":   len(self.epizodok),
            "megfigyeles_merete": VoidSwarmEnv._OBS_SIZE,
            "akadalyok_megfigyelesben": N_AKADALY_OBS,
            "akcio_tere":    9,
            "menet_idokorlat_mp": JATEKIDO_MP,
            "jutalom_struktura": {
                "tuleles_lepesenkent": 0.01,
                "kill":               2.0,
                "hp_vesztes":        -0.1,
                "halalozas":         -10.0,
                "felvett_xp_targy":    XP_JUTALOM,
                "xp_kozeledes_px":    XP_KOZELEDES,
            },
            "utolso_100_ep": self.epizodok[-100:],
        }
        with open(self.naplo_ut, "w", encoding="utf-8") as f:
            json.dump(adat, f, indent=2, ensure_ascii=False)


def tanit(
    lepesek=200_000,
    render=False,
    seed=None,
    modell_ut=MODEL_FAJL,
    naplo_ut=NAPLO_FAJL,
):
    env = VoidSwarmEnv(render_mode="human" if render else None)
    env = Monitor(env)

    modell = PPO(
        "MlpPolicy",
        env,
        verbose=0,
        seed=seed,
        device="cpu",
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        policy_kwargs={"net_arch": [128, 128]},
    )

    naplo = TanitasNaplo(naplo_ut=naplo_ut, render=render)
    print(f"Tanítás indul  |  {lepesek:,} lépés  |  modell: {modell_ut}.zip  |  napló: {naplo_ut}")
    modell.learn(total_timesteps=lepesek, callback=naplo)
    modell.save(modell_ut)
    env.close()
    print(f"Kész. Modell mentve: {modell_ut}.zip")
    return modell


def jatsszon(modell_ut=MODEL_FAJL):
    kezelo = AIKezelo(modell_ut)
    if not kezelo.van_modell():
        return

    env = VoidSwarmEnv(render_mode="human")
    modell = kezelo.modell
    obs, _ = env.reset()
    env.render()
    print("AI játszik. Kilépés: ESC vagy ablak bezárása.")

    try:
        while True:
            action, _ = modell.predict(obs[:modell.observation_space.shape[0]], deterministic=True)
            obs, _, terminated, truncated, info = env.step(int(action))
            env.render()
            if terminated or truncated:
                print(
                    f"Menet vége: {env.step_szam / SZIMULACIO_FPS:.1f} s, "
                    f"{info['felvett_xp_targyak']} felvett XP-tárgy."
                )
                break
    finally:
        env.close()


def _ervenyes_hf_repo(repo_id):
    if not repo_id or repo_id == HF_REPO_ID or "/" not in repo_id:
        print(
            "Adj meg egy valódi Hugging Face repository nevet "
            "(--repo felhasznalonev/modellnev)!"
        )
        return False
    return True


def feltolt_hf(repo_id, token=None, modell_ut=MODEL_FAJL, naplo_ut=NAPLO_FAJL):
    if not _ervenyes_hf_repo(repo_id):
        return
    from huggingface_hub import HfApi

    zip_ut = modell_ut if str(modell_ut).endswith(".zip") else f"{modell_ut}.zip"
    if not os.path.exists(zip_ut):
        print(f"Nincs elmentett modell: {zip_ut}  –  Először futtasd: --mod tanit")
        return
    api = HfApi()
    api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True, token=token)
    api.upload_file(
        path_or_fileobj=zip_ut, path_in_repo=Path(zip_ut).name,
        repo_id=repo_id, repo_type="model", token=token,
    )
    if os.path.exists(naplo_ut):
        api.upload_file(
            path_or_fileobj=naplo_ut, path_in_repo=Path(naplo_ut).name,
            repo_id=repo_id, repo_type="model", token=token,
        )
    print(f"Feltöltve: https://huggingface.co/{repo_id}")


def letolt_hf(repo_id, token=None, modell_ut=MODEL_FAJL):
    if not _ervenyes_hf_repo(repo_id):
        return
    from huggingface_hub import hf_hub_download

    fajlnev = Path(modell_ut).name
    if not fajlnev.endswith(".zip"):
        fajlnev = f"{fajlnev}.zip"
    ut = hf_hub_download(
        repo_id=repo_id, filename=fajlnev,
        token=token, local_dir=FORRAS_MAPPA,
    )
    print(f"Letöltve: {ut}")


class AIKezelo:
    def __init__(self, modell_nev=MODEL_FAJL):
        self.modell_nev = modell_nev
        self.modell = None
        self._betoltve = False
        self._betoltes()

    def _betoltes(self):
        try:
            cel = Path(self.modell_nev)
            if not cel.is_absolute():
                helyi = FORRAS_MAPPA / cel
                cel = helyi if helyi.with_suffix(".zip").exists() else cel
            if str(cel) == MODEL_FAJL and not cel.with_suffix(".zip").exists():
                cel = Path(REGI_MODEL_FAJL)
            self.modell = PPO.load(str(cel), device="cpu", seed=None)
            tamogatott_meretek = (
                (REGI_OBS_MERET,),
                (XP_OBS_MERET,),
                (VoidSwarmEnv._OBS_SIZE,),
            )
            if self.modell.observation_space.shape not in tamogatott_meretek:
                raise ValueError("A modell bemeneti mérete nem egyezik a játék által támogatott méretekkel.")
            self._betoltve = True
        except Exception as hiba:
            print(f"A modellt nem sikerült betölteni: {hiba}")
            self.modell = None
            self._betoltve = False

    def van_modell(self):
        return self._betoltve and self.modell is not None

    def szamits_obs(self, hajo, ellensegek, fegyverek, ui, akadalyok=None):
        if not self.van_modell():
            return np.zeros(VoidSwarmEnv._OBS_SIZE, dtype=np.float32)
        obs_meret = self.modell.observation_space.shape[0]
        return megfigyeles(
            hajo,
            ellensegek,
            fegyverek,
            ui,
            ui.elapsed_time,
            xp_adatok=obs_meret >= XP_OBS_MERET,
            akadalyok=akadalyok,
            akadaly_adatok=obs_meret >= VoidSwarmEnv._OBS_SIZE,
        )

    def dont(self, hajo, ellensegek, fegyverek, ui, cam_x, cam_y, zoom=1.0, akadalyok=None):
        if not self.van_modell():
            return 0, 0, ((hajo.poz.x - cam_x) * zoom, (hajo.poz.y - cam_y - 100) * zoom)

        obs = self.szamits_obs(hajo, ellensegek, fegyverek, ui, akadalyok=akadalyok)
        action, _ = self.modell.predict(obs, deterministic=True)
        mx, my = AKCIO_VEKTOROK.get(int(action), (0, 0))

        if ellensegek:
            legkozelebbi = min(ellensegek, key=lambda e: hajo.poz.distance_to(e.poz))
            kepernyo_cel = (
                (legkozelebbi.poz.x - cam_x) * zoom,
                (legkozelebbi.poz.y - cam_y) * zoom,
            )
        else:
            cel_y = (hajo.poz.y - cam_y + my * 100) if (mx or my) else (hajo.poz.y - cam_y - 100)
            kepernyo_cel = (
                (hajo.poz.x - cam_x + mx * 100) * zoom,
                cel_y * zoom,
            )

        return mx, my, kepernyo_cel


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Void Swarm AI – Megerősítéses tanulás (PPO)")
    parser.add_argument("--mod",     choices=["tanit", "jatsszon", "hf_feltolt", "hf_letolt"],
                        default="jatsszon", help="Futtatási mód (alapértelmezett: jatsszon)")
    parser.add_argument("--lepesek", type=int,  default=200_000,
                        help="Tanítási lépések száma (alapértelmezett: 200 000)")
    parser.add_argument("--render",  action="store_true",
                        help="Játék megjelenítése tanítás közben (lassabb)")
    parser.add_argument("--modell",  type=str,  default=MODEL_FAJL,
                        help="Modellfájl neve vagy elérési útja (.zip nélkül)")
    parser.add_argument("--seed",    type=int,  default=None,
                        help="Véletlenszám-generátor kezdőértéke tanításhoz")
    parser.add_argument("--repo",    type=str,  default=None,
                        help="HuggingFace repository (pl. sajatnev/void-swarm-ppo)")
    parser.add_argument("--token",   type=str,  default=None,
                        help="HuggingFace API token (write hozzáféréshez)")
    args = parser.parse_args()

    if   args.mod == "tanit":
        tanit(lepesek=args.lepesek, render=args.render, seed=args.seed, modell_ut=args.modell)
    elif args.mod == "jatsszon":
        jatsszon(modell_ut=args.modell)
    elif args.mod == "hf_feltolt":
        feltolt_hf(repo_id=args.repo, token=args.token, modell_ut=args.modell)
    elif args.mod == "hf_letolt":
        letolt_hf(repo_id=args.repo, token=args.token, modell_ut=args.modell)
