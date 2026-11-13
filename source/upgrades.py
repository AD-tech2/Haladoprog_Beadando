UPGRADES = [
    {
        "id":    "max_hp",
        "nev":   "Max HP +30",
        "leiras": ["Max életerő nő", "+30 HP"],
        "szin":  (180, 40, 40),
    },
    {
        "id":    "hp_teli",
        "nev":   "Gyógyítás",
        "leiras": ["Teljes HP", "visszatöltés"],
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
        "leiras": ["Lövési sebesség", "2x gyorsabb"],
        "szin":  (220, 160, 20),
    },
    {
        "id":    "aoe_sugar",
        "nev":   "Nagy robbanás",
        "leiras": ["AOE hatóterület", "+40 px"],
        "szin":  (180, 80, 220),
    },
    {
        "id":    "aoe_cooldown",
        "nev":   "Gyors AOE",
        "leiras": ["Robbanás cooldown", "-1 másodperc"],
        "szin":  (100, 60, 200),
    },
    {
        "id":    "dupla_loves",
        "nev":   "Kettős tűz",
        "leiras": ["Egyszerre 2", "lövedék indul"],
        "szin":  (220, 120, 20),
    },
    {
        "id":    "loves_sebesseg",
        "nev":   "Hiperlövedék",
        "leiras": ["Lövedék sebesség", "+150 px/s"],
        "szin":  (220, 220, 40),
    },
    {
        "id":    "xp_szorzo",
        "nev":   "XP Turbó",
        "leiras": ["Kill XP", "+1 szorzó"],
        "szin":  (80, 40, 180),
    },
    {
        "id":    "pancel",
        "nev":   "Páncélzat",
        "leiras": ["Sebzés csökken", "-5 HP/ütés"],
        "szin":  (100, 100, 140),
    },
]


def alkalmaz_upgrade(upgrade_id, hajo, fegyverek, ui):
    if upgrade_id == "max_hp":
        ui.max_hp += 30
        ui.hp = min(ui.hp + 30, ui.max_hp)
    elif upgrade_id == "hp_teli":
        ui.hp = ui.max_hp
    elif upgrade_id == "sebesseg":
        hajo.sebesseg += 50
    elif upgrade_id == "tuzgyorsasag":
        fegyverek.projektil_cooldown = max(150, fegyverek.projektil_cooldown - 200)
    elif upgrade_id == "aoe_sugar":
        fegyverek.aoe_sugar += 40
    elif upgrade_id == "aoe_cooldown":
        fegyverek.aoe_cooldown = max(500, fegyverek.aoe_cooldown - 1000)
    elif upgrade_id == "dupla_loves":
        fegyverek.dupla_loves = True
    elif upgrade_id == "loves_sebesseg":
        fegyverek.loves_sebesseg_bonus += 150
    elif upgrade_id == "xp_szorzo":
        ui.xp_szorzo += 1
    elif upgrade_id == "pancel":
        ui.sebzes_csokkentas += 5

