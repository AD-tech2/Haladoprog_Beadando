"""Reprodukálható SVG eredményábrák generálása a projektdokumentációhoz.

Futtatás a projekt gyökérmappájából:
    python source/abrak_generalasa.py
    python source/abrak_generalasa.py --meres
"""
import argparse
import json
from html import escape
from pathlib import Path

GYOKER = Path(__file__).resolve().parent.parent
FORRAS = GYOKER / "source"
EREDMENYEK = GYOKER / "eredmenyek"
NAPLO_UT = FORRAS / "tanitas_naplo_xp.json"

ROGZITETT_OSSZEHASONLITAS = [
    {"nev": "XP-PPO (500k)", "tuleles_s": 49.07, "szoras_s": 40.81, "kill": 70.40, "xp": 66.15, "szin": "#2563eb"},
    {"nev": "Korábbi PPO",   "tuleles_s": 84.78, "szoras_s": 28.15, "kill": 104.90, "xp": 3.80, "szin": "#7c3aed"},
    {"nev": "Véletlen mozgás", "tuleles_s": 18.51, "szoras_s": 1.43, "kill": 18.55, "xp": 1.35, "szin": "#d97706"},
    {"nev": "Helyben állás", "tuleles_s": 19.40, "szoras_s": 1.63, "kill": 20.10, "xp": 0.00, "szin": "#64748b"},
]


def _meres_futtatasa():
    import os
    import statistics
    import sys
    import numpy as np

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    sys.path.insert(0, str(FORRAS))
    from ai_jatekos import AIKezelo, MODEL_FAJL, REGI_MODEL_FAJL, SZIMULACIO_FPS, VoidSwarmEnv

    env = VoidSwarmEnv()
    modellek = [
        ("XP-PPO (500k)", AIKezelo(MODEL_FAJL).modell, "#2563eb"),
        ("Korábbi PPO", AIKezelo(REGI_MODEL_FAJL).modell, "#7c3aed"),
        ("Véletlen mozgás", "random", "#d97706"),
        ("Helyben állás", "idle", "#64748b"),
    ]
    eredmenyek = []
    try:
        for nev, modell, szin in modellek:
            idok, killek, xp_k = [], [], []
            for seed in range(201, 221):
                obs, _ = env.reset(seed=seed)
                rng = np.random.default_rng(seed)
                vege = False
                while not vege:
                    if modell == "random":
                        akcio = int(rng.integers(0, 9))
                    elif modell == "idle":
                        akcio = 0
                    else:
                        akcio, _ = modell.predict(obs[:modell.observation_space.shape[0]], deterministic=True)
                        akcio = int(akcio)
                    obs, _, term, trunc, info = env.step(akcio)
                    vege = term or trunc
                idok.append(env.step_szam / SZIMULACIO_FPS)
                killek.append(env.sim.kill_count)
                xp_k.append(info["felvett_xp_targyak"])
            eredmenyek.append({
                "nev": nev,
                "tuleles_s": round(statistics.mean(idok), 2),
                "szoras_s": round(statistics.pstdev(idok), 2),
                "kill": round(statistics.mean(killek), 2),
                "xp": round(statistics.mean(xp_k), 2),
                "szin": szin,
            })
    finally:
        env.close()
    return eredmenyek


def _svg_oszlopdiagram(adatok, cel_ut):
    w, h = 980, 440
    panelek = [
        ("Átlagos túlélés (s)", "tuleles_s", 120.0, 40),
        ("Átlagos legyőzött ellenfél (db)", "kill", 120.0, 345),
        ("Átlagos felvett XP-tárgy (db)", "xp", 80.0, 650),
    ]
    elemek = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="12" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>',
        '<text x="490" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        'font-size="19" font-weight="700" fill="#0f172a">'
        'Vezérlések összehasonlítása a 2 perces szimulációban (20 menet, 201–220 magok)</text>',
    ]

    pw, ph = 275, 255
    top_y = 85

    for cim, kulcs, max_ertek, px in panelek:
        elemek.append(f'<rect x="{px}" y="{top_y}" width="{pw}" height="{ph}" rx="8" fill="#ffffff" stroke="#e2e8f0"/>')
        elemek.append(
            f'<text x="{px + pw / 2:.1f}" y="{top_y - 12}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="600" fill="#1e293b">'
            f'{escape(cim)}</text>'
        )
        plot_x = px + 36
        plot_w = pw - 48
        plot_y = top_y + 18
        plot_h = ph - 40

        for step_idx in range(5):
            frac = step_idx / 4
            gy = plot_y + plot_h * (1 - frac)
            val = max_ertek * frac
            elemek.append(
                f'<line x1="{plot_x}" y1="{gy:.1f}" x2="{plot_x + plot_w}" y2="{gy:.1f}" '
                f'stroke="#e2e8f0" stroke-width="1"/>'
            )
            elemek.append(
                f'<text x="{plot_x - 6}" y="{gy + 4:.1f}" text-anchor="end" '
                f'font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">{val:.0f}</text>'
            )

        bar_slot = plot_w / len(adatok)
        bar_w = bar_slot * 0.62
        for idx, sor in enumerate(adatok):
            val = sor[kulcs]
            bh = (val / max_ertek) * plot_h
            bx = plot_x + idx * bar_slot + (bar_slot - bar_w) / 2
            by = plot_y + plot_h - bh
            elemek.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{max(1.5, bh):.1f}" '
                f'rx="4" fill="{sor["szin"]}"/>'
            )
            elemek.append(
                f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" '
                f'font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="600" fill="#0f172a">'
                f'{val:.2f}</text>'
            )

    leg_y = top_y + ph + 44
    start_lx = 155
    for idx, sor in enumerate(adatok):
        lx = start_lx + idx * 185
        elemek.append(f'<rect x="{lx}" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{sor["szin"]}"/>')
        elemek.append(
            f'<text x="{lx + 20}" y="{leg_y}" font-family="Segoe UI, Arial, sans-serif" '
            f'font-size="13" fill="#1e293b">{escape(sor["nev"])}</text>'
        )

    elemek.append(
        f'<text x="490" y="{h - 16}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="11" fill="#475569">'
        f'Mindkét PPO-modell 4/20 menetben érte el a 120 s-os határt; az XP-PPO 20/20 menetben gyűjtött XP-t '
        f'(átl. 66,15 vs. 3,80).</text>'
    )
    elemek.append("</svg>")
    cel_ut.write_text("\n".join(elemek), encoding="utf-8")


def _mozgo_atlag(ertekek, ablak=10):
    eredmeny = []
    for i in range(len(ertekek)):
        kezdet = max(0, i - ablak + 1)
        szelet = ertekek[kezdet:i + 1]
        eredmeny.append(sum(szelet) / len(szelet))
    return eredmeny


def _svg_tanitas_gorbe(naplo, cel_ut):
    epizodok = naplo["utolso_100_ep"]
    ep_szamok = [e["ep"] for e in epizodok]
    jutalmak = [e["jutalom"] for e in epizodok]
    xp_k = [e["felvett_xp_targyak"] for e in epizodok]
    jut_ma = _mozgo_atlag(jutalmak, 10)
    xp_ma = _mozgo_atlag(xp_k, 10)

    w, h = 980, 460
    elemek = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="12" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>',
        f'<text x="490" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="19" font-weight="700" fill="#0f172a">'
        f'XP-PPO tanítási napló (utolsó {len(epizodok)} epizód, összesen {naplo["osszes_lepes"]:,} lépés)</text>',
    ]

    panelek = [
        ("Epizódonkénti összjutalom", jutalmak, jut_ma, 2200.0, 55, "#2563eb", "#93c5fd"),
        ("Felvett XP-tárgyak / epizód", xp_k, xp_ma, 220.0, 520, "#059669", "#6ee7b7"),
    ]
    pw, ph = 405, 290
    top_y = 82
    min_ep, max_ep = min(ep_szamok), max(ep_szamok)
    ep_span = max(1, max_ep - min_ep)

    for cim, nyers, atlag, max_y, px, fo_szin, halvany_szin in panelek:
        elemek.append(f'<rect x="{px}" y="{top_y}" width="{pw}" height="{ph}" rx="8" fill="#ffffff" stroke="#e2e8f0"/>')
        elemek.append(
            f'<text x="{px + pw / 2:.1f}" y="{top_y - 12}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="600" fill="#1e293b">'
            f'{escape(cim)}</text>'
        )
        plot_x = px + 48
        plot_w = pw - 66
        plot_y = top_y + 18
        plot_h = ph - 48

        for idx in range(5):
            frac = idx / 4
            gy = plot_y + plot_h * (1 - frac)
            elemek.append(
                f'<line x1="{plot_x}" y1="{gy:.1f}" x2="{plot_x + plot_w}" y2="{gy:.1f}" '
                f'stroke="#e2e8f0" stroke-width="1"/>'
            )
            elemek.append(
                f'<text x="{plot_x - 6}" y="{gy + 4:.1f}" text-anchor="end" '
                f'font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">'
                f'{max_y * frac:.0f}</text>'
            )

        for ep_tick in range(min_ep, max_ep + 1, 20):
            tx = plot_x + ((ep_tick - min_ep) / ep_span) * plot_w
            elemek.append(
                f'<text x="{tx:.1f}" y="{plot_y + plot_h + 16}" text-anchor="middle" '
                f'font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">{ep_tick}</text>'
            )
        elemek.append(
            f'<text x="{plot_x + plot_w / 2:.1f}" y="{plot_y + plot_h + 29}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#475569">Epizód sorszáma</text>'
        )

        nyers_pts = []
        atlag_pts = []
        for i, ep_info in enumerate(epizodok):
            x = plot_x + ((ep_info["ep"] - min_ep) / ep_span) * plot_w
            yn = plot_y + plot_h - min(1.0, nyers[i] / max_y) * plot_h
            ya = plot_y + plot_h - min(1.0, atlag[i] / max_y) * plot_h
            nyers_pts.append(f"{x:.1f},{yn:.1f}")
            atlag_pts.append(f"{x:.1f},{ya:.1f}")

        elemek.append(
            f'<polyline fill="none" stroke="{halvany_szin}" stroke-width="1.4" points="{" ".join(nyers_pts)}"/>'
        )
        elemek.append(
            f'<polyline fill="none" stroke="{fo_szin}" stroke-width="2.6" points="{" ".join(atlag_pts)}"/>'
        )

        for i, ep_info in enumerate(epizodok):
            if ep_info["lepesek"] >= 7200:
                x = plot_x + ((ep_info["ep"] - min_ep) / ep_span) * plot_w
                yn = plot_y + plot_h - min(1.0, nyers[i] / max_y) * plot_h
                elemek.append(f'<circle cx="{x:.1f}" cy="{yn:.1f}" r="3.5" fill="#dc2626" stroke="#ffffff" stroke-width="1"/>')

    leg_y = top_y + ph + 46
    elemek.extend([
        f'<line x1="165" y1="{leg_y - 4}" x2="195" y2="{leg_y - 4}" stroke="#93c5fd" stroke-width="2"/>',
        f'<text x="203" y="{leg_y}" font-family="Segoe UI, Arial, sans-serif" font-size="13" fill="#1e293b">Epizód érték</text>',
        f'<line x1="335" y1="{leg_y - 4}" x2="365" y2="{leg_y - 4}" stroke="#2563eb" stroke-width="3"/>',
        f'<text x="373" y="{leg_y}" font-family="Segoe UI, Arial, sans-serif" font-size="13" fill="#1e293b">10 epizódos mozgóátlag</text>',
        f'<circle cx="585" cy="{leg_y - 4}" r="4.5" fill="#dc2626"/>',
        f'<text x="597" y="{leg_y}" font-family="Segoe UI, Arial, sans-serif" font-size="13" fill="#1e293b">2 perces (7200 lépéses) túlélés</text>',
    ])
    elemek.append("</svg>")
    cel_ut.write_text("\n".join(elemek), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Eredményábrák (SVG) generálása")
    parser.add_argument("--meres", action="store_true", help="Friss szimulációs mérés futtatása a rögzített adatok helyett")
    args = parser.parse_args()

    EREDMENYEK.mkdir(parents=True, exist_ok=True)
    osszehasonlitas = _meres_futtatasa() if args.meres else ROGZITETT_OSSZEHASONLITAS
    _svg_oszlopdiagram(osszehasonlitas, EREDMENYEK / "modell_osszehasonlitas.svg")

    with open(NAPLO_UT, encoding="utf-8") as f:
        naplo = json.load(f)
    _svg_tanitas_gorbe(naplo, EREDMENYEK / "tanitas_gorbe.svg")
    print("Ábrák elkészültek:", EREDMENYEK / "modell_osszehasonlitas.svg", EREDMENYEK / "tanitas_gorbe.svg")


if __name__ == "__main__":
    main()
