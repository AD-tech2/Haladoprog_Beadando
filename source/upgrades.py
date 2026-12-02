import random


UPGRADES = [
    {
        "id":    "max_hp",
        "nev":   "Erősebb hajótest",
        "leiras": ["Maximális életerő: +30", "Aktuális életerő: +30"],
        "szin":  (180, 40, 40),
    },
    {
        "id":    "hp_teli",
        "nev":   "Gyógyítás",
        "leiras": ["Az életerő teljes", "visszatöltése"],
        "szin":  (40, 180, 40),
    },
    {
        "id":    "sebesseg",
        "nev":   "Turbóhajtómű",
        "leiras": ["Mozgássebesség", "+50 px/s"],
        "szin":  (40, 180, 180),
    },
    {
        "id":    "tuzgyorsasag",
        "nev":   "Gépágyú",
        "leiras": ["Lövések közötti idő: −100 ms", "Minimum: 150 ms"],
        "szin":  (220, 160, 20),
    },
    {
        "id":    "aoe_sugar",
        "nev":   "Nagy robbanás",
        "leiras": ["A robbanás sugara", "+40 px"],
        "szin":  (180, 80, 220),
    },
    {
        "id":    "aoe_cooldown",
        "nev":   "Gyors robbanás",
        "leiras": ["Robbanások közötti idő: −1 s", "Minimum: 0,5 s"],
        "szin":  (100, 60, 200),
    },
    {
        "id":    "dupla_loves",
        "suly": 1,
        "ritka": True,
        "egyszeri": True,
        "nev":   "Kettős tűz",
        "leiras": ["Egyszerre 2", "lövedék indul"],
        "szin":  (220, 120, 20),
    },
    {
        "id":    "loves_sebesseg",
        "nev":   "Hiperlövedék",
        "leiras": ["Lövedéksebesség", "+150 px/s"],
        "szin":  (220, 220, 40),
    },
    {
        "id":    "xp_szorzo",
        "suly": 1,
        "ritka": True,
        "nev":   "XP-turbó",
        "leiras": ["A felvett XP szorzója", "+0,5 felvételkor"],
        "szin":  (80, 40, 180),
    },
    {
        "id":    "pancel",
        "nev":   "Páncélzat",
        "leiras": ["Elszenvedett sebzés: −5", "Minimum: 1 találatonként"],
        "szin":  (100, 100, 140),
    },
]


def sorsol_upgradek(fegyverek, darab=3, rng=None):
    """Súlyozott sorsolás ismétlés nélkül; gyakori súly: 5, ritka: 1."""
    rng = rng or random
    elerheto = [u for u in UPGRADES
                if not (u.get("egyszeri") and getattr(fegyverek, u["id"], False))]
    eredmeny = []
    for _ in range(min(darab, len(elerheto))):
        valasztott = rng.choices(elerheto, weights=[u.get("suly", 5) for u in elerheto], k=1)[0]
        eredmeny.append(valasztott)
        elerheto.remove(valasztott)
    return eredmeny


def alkalmaz_upgrade(upgrade_id, hajo, fegyverek, ui):
    if upgrade_id == "max_hp":
        ui.max_hp += 30
        ui.hp = min(ui.hp + 30, ui.max_hp)
    elif upgrade_id == "hp_teli":
        ui.hp = ui.max_hp
    elif upgrade_id == "sebesseg":
        hajo.sebesseg += 50
    elif upgrade_id == "tuzgyorsasag":
        fegyverek.projektil_cooldown = max(150, fegyverek.projektil_cooldown - 100)
    elif upgrade_id == "aoe_sugar":
        fegyverek.aoe_sugar += 40
    elif upgrade_id == "aoe_cooldown":
        fegyverek.aoe_cooldown = max(500, fegyverek.aoe_cooldown - 1000)
    elif upgrade_id == "dupla_loves":
        fegyverek.dupla_loves = True
    elif upgrade_id == "loves_sebesseg":
        fegyverek.loves_sebesseg_bonus += 150
    elif upgrade_id == "xp_szorzo":
        ui.xp_szorzo += 0.5
    elif upgrade_id == "pancel":
        ui.sebzes_csokkentes += 5
