# Void Swarm – Játékdokumentáció

A Void Swarm Pythonban, Pygame használatával készült, felülnézetes túlélőjáték.
A játékos egy űrhajót irányít; a fegyverek automatikusan működnek.
A cél a túlélés, az ellenfelek legyőzése, az XP összegyűjtése és a hajó fejlesztése.

## Indítás és irányítás

A projekt gyökérmappájából: `python source/main.py`.
A futtatáshoz Python és Pygame szükséges. Az ellenőrzések Python 3.14.5 és
pygame-ce 2.5.8 használatával futottak.

<<<<<<< HEAD
1. [Projektáttekintés](#1-projektáttekintés)
2. [Fájlstruktúra és modulkapcsolatok](#2-fájlstruktúra-és-modulkapcsolatok)
3. [Játékállapot-gép (State Machine)](#3-játékállapot-gép-state-machine)
4. [Game Loop folyamat](#4-game-loop-folyamat)
5. [Modulok részletes leírása](#5-modulok-részletes-leírása)
   - 5.1 [main.py](#51-mainpy)
   - 5.2 [sprite_entitasok.py](#52-sprite_entitasokpy)
   - 5.3 [fegyver_motor.py](#53-fegyver_motorpy)
   - 5.4 [ui_motor.py](#54-ui_motorpy)
   - 5.5 [upgrades.py](#55-upgradespy)
   - 5.6 [ai_jatekos.py](#56-ai_jatekospy--huggingface--ppo-ai-robot)
   - 5.7 [eroforrasok.py](#57-eroforrasokpy)
   - 5.8 [entitasok.py](#58-entitasokpy-örökség-modul)
6. [Kulcsmechanizmusok kódpéldákkal](#6-kulcsmechanizmusok-kódpéldákkal)
7. [Asset-ek](#7-asset-ek)

---

## 1. Projektáttekintés

**Void Swarm** egy Pygame-alapú 2D felülnézetes túlélő lövöldözős játék. A játékos vagy a beépített megerősítéses tanulással (Reinforcement Learning - PPO) felkészített AI egy űrhajót irányít végtelenített, csempézett űr felett, aszteroidák és roncsok között navigálva az ellenséges lények ellen. A fegyverrendszer automatikusan céloz és tüzel, miközben a szintlépésekkel különféle kártyás fejlesztések választhatók.

**Főbb jellemzők:**

| Tulajdonság | Részlet |
|---|---|
| Motor | Pygame 2.x (pygame-ce kompatibilis) |
| Nézőpont | 2D top-down, dinamikus kamera a hajó körül |
| Irányítás | WASD / Nyilak mozgás, egér / AI célzás, F11 teljes képernyő |
| Fegyverek | Automatikus fegyverek: legközelebbi ellenfélre célzó lézer + periodikus AOE hullám |
| Progresszió | Drop XP gömbök → Szintlépés → 3 kártyás fejlesztésválasztás |
| Mesterséges Intelligencia | Megerősítéses tanulás (PPO), HuggingFace integráció, egygombos AI indítás |
| Felbontás | 800 × 600 px (SCALED ablak / Fullscreen) |
| Célzott FPS | 60 |
=======
| Billentyű vagy eszköz | Művelet |
|---|---|
| Enter | Játék indítása vagy új játék vereség után |
| WASD | Mozgás |
| Egér | A hajó elforgatása; a lövés automatikusan a legközelebbi ellenfelet célozza |
| Bal egérgomb | Fejlesztés kiválasztása szintlépéskor |
| F11 | Váltás teljes képernyős és ablakos megjelenítés között |
| Esc | Kilépés a játékból bármelyik állapotban |
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514

A játék felbontása 1920 × 1080 képpont, célzott képfrissítése 60 FPS.
A Pygame SCALED megjelenítése a fizikai ablak méretéhez igazítja a képet és az egérkoordinátákat.

## A program felépítése

<<<<<<< HEAD
```
Haladoprog_Beadando/
├── source/
│   ├── main.py               ← Belépési pont, vezérlőhurok (game loop)
│   ├── sprite_entitasok.py   ← Hajo, Ellenseg, Lovedek, Akadaly, XpTargy
│   ├── fegyver_motor.py      ← FegyverKezelo (lézer, AOE, drop XP)
│   ├── ui_motor.py           ← JatekAllapot (HUD, kártyák, AI indítógombok)
│   ├── upgrades.py           ← Fejlesztési kártyák definíciói és logikája
│   ├── ai_jatekos.py         ← PPO AI modell, Gymnasium környezet, AIKezelo
│   ├── eroforrasok.py        ← Munkakönyvtár-független asset betöltés
│   ├── tanitas_naplo.json    ← AI tanulási folyamat naplója
│   ├── void_swarm_ppo.zip    ← Betanított neurális háló súlyai
│   └── entitasok.py          ← Régi téglalap-alapú prototípus (örökség)
└── assets/
    ├── hatter.jpg            ← Végteleníthető háttértextúra
    ├── urhajo1.png           ← Játékos űrhajó sprite
    ├── alien1.png            ← Ellenség sprite
    ├── laser.png             ← Lézerlövedék sprite
    ├── xp.png                ← Tapasztalati pont gömb sprite
    ├── aszteroida.png        ← Forgó kőakadály
    ├── aszteroida2.png       ← Nagy méretű aszteroida
    ├── urszemetke.png        ← Fém űrhajóroncs akadály
    └── gazfelho.png          ← Átlátszó űrgáz felhő
```

```mermaid
graph TD
    main["main.py\n(Vezérlőmag)"]
    sprite["sprite_entitasok.py\nHajo · Ellenseg · Lovedek · Akadaly · XpTargy"]
    fegyver["fegyver_motor.py\nFegyverKezelo"]
    ui["ui_motor.py\nJatekAllapot (HUD, Kártyák, Gombok)"]
    upgrades["upgrades.py\nFejlesztési rendszer"]
    ai["ai_jatekos.py\nAIKezelo · VoidSwarmEnv · PPO"]
    eroforras["eroforrasok.py\nAsset kezelő"]

    main -->|importál| sprite
    main -->|importál| fegyver
    main -->|importál| ui
    main -->|importál| upgrades
    main -->|importál| ai
    main -->|importál| eroforras
    fegyver -->|használ| sprite
    ai -->|használ| sprite
    ai -->|használ| fegyver
    ai -->|használ| upgrades
```

---

## 3. Játékállapot-gép (State Machine)

A `JatekAllapot` osztály állapotgépe 4 fő állapotot kezel:

```mermaid
stateDiagram-v2
    [*] --> START

    START --> PLAYING : Start gomb / ENTER (Ember) vagy AI gomb / 'A' betű (AI)

    PLAYING --> LEVEL_UP : XP eléri a határt
    PLAYING --> GAME_OVER : HP = 0

    LEVEL_UP --> PLAYING : Kártyára kattintás (Ember) vagy Automata választás (AI)

    GAME_OVER --> PLAYING : Újraindítás gomb / ENTER (Ember) vagy AI újra gomb / 'A' (AI)
```

| Állapot | Leírás |
|---|---|
| `START` | Főmenü: Emberi indítás gomb, 🤖 AI Játékos indítása gomb |
| `PLAYING` | Valós idejű játék: HUD (HP, XP, Idő, Kill), interaktív `[ 🤖 AI átvétel / AI: BE ]` kapcsoló gombbal |
| `LEVEL_UP` | Játékidő szünetel: 3 fejlesztési kártya jelenik meg. Ember kattinthat, vagy AI módban az AI automatikusan választ |
| `GAME_OVER` | Játék vége összegzés: Újraindítás gombok (Emberi és AI indítás külön) |
=======
| Fájl | Feladat |
|---|---|
| `source/main.py` | Inicializálás, eseménykezelés, főciklus és megjelenítés |
| `source/sprite_entitasok.py` | Hajó, ellenfél, lövedék, akadály és felvehető XP |
| `source/fegyver_motor.py` | Automatikus fegyverek, találatok, XP-tárgyak létrehozása |
| `source/ui_motor.py` | Játékállapot, életerő, XP, szintlépés és kezelőfelület |
| `source/upgrades.py` | Fejlesztések, súlyozott sorsolás és hatások alkalmazása |
| `source/eroforrasok.py` | Az assetek munkakönyvtártól független elérése |
| `source/entitasok.py` | Korábbi, téglalapokkal megjelenített változat; a főprogram nem használja |
| `python_teszt_kornyezet_fajlok/` | Korábbi, külön futtatható interaktív prototípusok |
| `tests/test_jatekmenet.py` | Automatikus ellenőrzések |
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514

## Játékállapotok

- `START`: kezdőképernyő, indítás az Enter billentyűvel.
- `PLAYING`: aktív játékmenet.
- `LEVEL_UP`: a játékmenet szünetel, három fejlesztés közül lehet választani.
- `GAME_OVER`: a hajó életereje elfogyott; az Enter új menetet indít.

<<<<<<< HEAD
```mermaid
flowchart TD
    A["clock.tick(60)\ndt kiszámítása"] --> B["Eseménykezelés\n(Billentyűzet + Egérkattintások)"]
    B --> C{Kattintás vagy Állapot?}

    C -->|START: Ember gomb| D["ui.reset(), ui.ai_mod = False"]
    C -->|START: AI gomb| E["ui.reset(), ui.ai_mod = True"]
    C -->|HUD: AI kapcsoló gomb| F["ui.ai_mod = not ui.ai_mod"]
    C -->|LEVEL_UP| G["Kártyaválasztás (Kézi vagy AI időzített)"]

    D --> H["Játéklogika frissítése"]
    E --> H
    F --> H
    G --> H

    H --> I{ui.ai_mod aktív?}
    I -->|Igen| J["ai_kezelo.dont(...) -> AI mozgás + orr-célzás"]
    I -->|Nem| K["WASD billentyűk + Egér felé forgás"]

    J --> L["Ellenségek + Akadályok + Fegyverek frissítése"]
    K --> L
    L --> M["Grafikai rétegek kirajzolása (Háttér -> Akadályok -> XP -> Ellenségek -> Lövedékek -> Hajó -> HUD/Gombok)"]
    M --> N["pygame.display.flip()"]
    N --> A
```
=======
Az Esc minden állapotban bezárja a játékot. Az F11 minden állapotban használható.
Új menetben a hajó, a fegyverek, az ellenfelek, az akadályok és a földön maradt XP is alaphelyzetbe kerül.

## Mozgás, kamera és megjelenítés

A mozgás másodpercben mért időlépéssel (`dt`) számol. Az átlós mozgás irányvektora
normalizált, ezért nem gyorsabb az egyenes mozgásnál. A hajó kezdősebessége
180 képpont/s, az ellenfeleké 150 képpont/s.

A kamera a hajó közepét követi. A világkoordinátákból a kamera eltolásának
kivonásával keletkeznek a képernyő-koordináták. A háttér az eredeti méretében
csempéződik. A sprite-ok simított, képaránytartó átméretezéssel jelennek meg;
a hajó és a forgó akadályok szűrt forgatást használnak. A lövedék képe a haladási irányba fordul.

## Ellenfelek és akadályok
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514

Új ellenfél 500 ms-onként jelenik meg a képernyőn kívül, véletlenszerű oldalon,
és a hajó felé mozog. Ütközéskor eltűnik, és alaphelyzetben 15 sebzést okoz.
Ez az ütközés nem számít fegyveres győzelemnek, ezért nem ad XP-t.
Az ellenfelek mozgása előre megírt szabályt követ, nem gépi tanulás eredménye.

Akadály 4 másodpercenként jelenik meg. Legalább tíz meglévő akadálynál a legrégebbi
halványulni kezd, majd eltűnik. Az akadályok eltérítik a hajót és az ellenfeleket,
és megállítják a lövedékeket.

## Fegyverek és XP

<<<<<<< HEAD
A központi belépési pont. Összekapcsolja a játékos bemeneteket, az AI döntéseket, a fizikai ütközéseket és a megjelenítést.

- **Kétirányú játékos mód:** A játékos a menüben lévő gombbal vagy az `A` billentyűvel bármikor indíthatja az AI-t, illetve játék közben a felső sávban lévő gombbal bármelyik pillanatban átadhatja az irányítást a mesterséges intelligenciának (és vissza).
- **Megjelenítés:** A játékot ablakként és F11-gyel skálázott teljes képernyőn is futtathatjuk.

### 5.2 `sprite_entitasok.py`

A vizuális és fizikai játékelemek definíciója:
- **`Hajo`**: Irányítható űrhajó, dinamikus forgatással, mozgási vektorral.
- **`Ellenseg`**: Követő mozgást végző idegen lény.
- **`Akadaly`**: Különféle aszteroidák, roncsok és gázfelhők, amelyek akadályozzák a hajót, lökik a lényeket, és felfogják a lézereket. Idővel finoman elhalványulnak ha sok új akadály érkezik.
- **`XpTargy`**: Ellenségek elpusztításakor hátrahagyott, begyűjthető tapasztalati gömb.
- **`Lovedek`**: Sebességgel és iránnyal rendelkező lézerlövedék.

### 5.3 `fegyver_motor.py`

A `FegyverKezelo` felelős az arzenálért:
- Automatikus távolsági lézerfegyver (legközelebbi célpontra tüzel).
- Dupla lövés opció (két párhuzamos lézersugár).
- Körkörös AOE energiaimpulzus, amely a hajó körül törli az ellenfeleket.
- XP gömbök lehelyezése legyőzött ellenségek után.

### 5.4 `ui_motor.py`

A felhasználói felület és állapotkezelő.
- **Gombok kezelése:**
  - `btn_start` és `btn_ai` a nyitóképernyőn.
  - `btn_hud_ai` a játék közbeni gyors AI átvételhez.
  - `btn_restart` és `btn_restart_ai` a Game Over képernyőn.
- **Hover effektek:** A kurzor rámutatásakor a gombok kiemelő kerettel és világosabb háttérrel reagálnak.
- **Szintlépési kártyák:** 3 kártya kirajzolása leírással, egyedi színekkel és ritkaság-jelzésekkel.

### 5.5 `upgrades.py`

Rugalmas fejlesztési pool:
- Életerő növelés, azonnali javítás.
- Hajtómű sebességfokozás.
- Lézer gépágyú tűzgyorsaság és hiperlövedék sebesség.
- AOE területnövelés és cooldown csökkentés.
- Kettős tűz (dupla lézer).
- XP szorzó turbó és páncélzat (bejövő sebzéscsökkentés).

### 5.6 `ai_jatekos.py` – HuggingFace & PPO AI Robot

A játékhoz készült önálló gépi tanulási modul, amely a modern megerősítéses tanulás (Reinforcement Learning) **PPO (Proximal Policy Optimization)** algoritmusát használja a `stable-baselines3` és `gymnasium` könyvtárak segítségével:

- **`VoidSwarmEnv`**: Egyéni Gymnasium környezet, 21 dimenziós megfigyelési térrel:
  - 1 érték: Hajó aktuális életerő aránya.
  - 18 érték: A 6 legközelebbi ellenség relatív X, Y pozíciója és távolsága normalizálva.
  - 2 érték: AOE és lézer fegyverek újratöltődési állapota.
- **9 lehetséges akció:** Állás, valamint a 8 égtáj felé való mozgás.
- **Jutalomrendszer (Reward shaping):**
  - Túlélt lépésekért jutalom (+0.01 / lépés).
  - Ellenségek kiiktatásáért magas bónusz (+2.0 / kill).
  - Életerő veszteségért és megsemmisülésért büntetés (-0.1 és -10.0).
- **`AIKezelo` osztály:** A játék főprogramja ebből az osztályból futtatja le a betanult `void_swarm_ppo.zip` modellt, azonnali (0.3 milliszekundumos) válaszidővel.
- **HuggingFace Hub integráció:** A CLI kapcsolókkal a modell egyetlen paranccsal feltölthető vagy letölthető a HuggingFace felületéről (`--mod hf_feltolt`, `--mod hf_letolt`).

### 5.7 `eroforrasok.py`

Munkakönyvtár-független útvonalkezelő segédprogram, amely gondoskodik róla, hogy a játék bármely mappából indítva megtalálja az `assets/` fájlokat.

### 5.8 `entitasok.py` (örökség-modul)

A kezdeti prototípus egyszerűsített geometriai alakzatokkal, összehasonlítási célból megtartva.

---

## 6. Kulcsmechanizmusok kódpéldákkal

### Az AI indítása és átadása a játékon belülről

A játékos egyetlen kattintással rábízhatja a játékot a betanított neurális hálóra:

```python
if ui.ai_mod and ai_kezelo.van_modell():
    mx, my, irany_poz = ai_kezelo.dont(hajo, ellensegek, fegyverek, ui, cam_offset_x, cam_offset_y)
    move = pygame.math.Vector2(mx, my)
    if move.length() > 0:
        hajo.poz += move.normalize() * hajo.sebesseg * dt
else:
    gombok = pygame.key.get_pressed()
    hajo.mozog(gombok, dt)
    irany_poz = pygame.mouse.get_pos()
```

### Delta-time alapú mozgás

Minden mozgás `dt`-vel (másodpercben mért képkocka-idő) van skálázva, így a játék framerate-független:

```python
dt = clock.tick(60) / 1000.0
self.poz += move.normalize() * self.sebesseg * dt
```

### Automata szintlépés AI vezérlésnél

Amikor az AI játszik, a szintlépési képernyő nem blokkolja a játékot: egy rövid (450 ms) vizuális áttekintés után a robot önállóan kiválaszt egy fejlesztési kártyát, és a küzdelem folytatódik.

---

## 7. Asset-ek

Az összes grafikai elem az `assets/` könyvtárban található:

| Fájl | Típus | Felhasználás |
|---|---|---|
| `hatter.jpg` | JPG | Végtelenített űrtextúra |
| `urhajo1.png` | PNG (Alpha) | Játékos űrhajó |
| `alien1.png` | PNG (Alpha) | Ellenséges idegen |
| `laser.png` | PNG (Alpha) | Lézersugár lövedék |
| `xp.png` | PNG (Alpha) | Tapasztalati kristálygömb |
| `aszteroida.png` | PNG (Alpha) | Kisebb forgó aszteroida |
| `aszteroida2.png` | PNG (Alpha) | Nagy forgó aszteroida |
| `urszemetke.png` | PNG (Alpha) | Forgó űrszemét roncs |
| `gazfelho.png` | PNG (Alpha) | Zöldes űrgáz ködfelhő |
=======
A lövedékfegyver alaphelyzetben 1000 ms-onként lő a legközelebbi ellenfél felé.
A lövedék kezdősebessége 600 képpont/s. Találatkor, akadálynak ütközéskor vagy
a hajótól 1000 képpontnál távolabb kerülve eltűnik.

A területi robbanás alaphelyzetben 3 másodpercenként aktiválódik, és a hajó
120 képpontos környezetében lévő ellenfeleket pusztítja el. A vizuális jelzés
15 rajzolási képkockán át látható. A fegyverek időzítése a szintlépési szünetet nem számítja bele.

Minden fegyverrel legyőzött ellenfél helyén egy 30 alapértékű XP-tárgy marad,
az `assets/xp.png` képével. XP csak a tárgy érintésével szerezhető.
A felvétel pillanatában érvényes XP-szorzó módosítja a kapott mennyiséget.

A kezdő XP-határ 100. Szintlépéskor a felhasznált XP levonódik, a maradék megmarad,
a következő határ pedig az előző 1,2-szeresének egész része. Ha a maradék újabb
szintlépéshez is elegendő, újabb fejlesztésválasztás következik.
A szintlépés önmagában nem gyógyít.

## Fejlesztések

| Fejlesztés | Hatás |
|---|---|
| Erősebb hajótest | Maximális és aktuális életerő +30 |
| Gyógyítás | Aktuális életerő feltöltése a maximumra |
| Turbóhajtómű | Mozgássebesség +50 képpont/s |
| Gépágyú | Lövések közötti idő −200 ms, minimum 150 ms |
| Nagy robbanás | Robbanási sugár +40 képpont |
| Gyors robbanás | Robbanások közötti idő −1 s, minimum 0,5 s |
| Kettős tűz | Két párhuzamos lövedék; ritka, menetenként egyszer szerezhető meg |
| Hiperlövedék | Lövedéksebesség +150 képpont/s |
| XP-turbó | XP-szorzó +1; ritka, többször is megszerezhető |
| Páncélzat | Találatonkénti sebzés −5, minimum 1 |

A sorsolás három különböző fejlesztést ajánl fel. A gyakori fejlesztések súlya 5,
a ritkáké 1. Ezek relatív súlyok, nem rögzített megjelenési százalékok.
A már megszerzett kettős lövés kikerül a kínálatból az adott menet végéig.

## Assetek

Az `assets/` mappa tartalmazza a hátteret (`hatter.jpg`), a hajót (`urhajo1.png`),
az ellenfelet (`alien1.png`), a lövedéket (`laser.png`), az XP-t (`xp.png`), valamint
az akadályok képeit (`aszteroida.png`, `aszteroida2.png`, `urszemetke.png`, `gazfelho.png`).
A simított megjelenítés az eredeti fájlok részletességét nem növeli.

## Ellenőrzés

Az automatikus tesztek futtatása: `python -m unittest discover -s tests -v`.
A tesztek az XP keletkezését és felvételét, az XP-szorzót, az egyszeri fejlesztést,
a sorsolási súlyokat, a többszörös szintlépést és a halál állapotát ellenőrzik.
A tényleges teljes képernyős megjelenést a használt kijelzőn is érdemes ellenőrizni.
>>>>>>> abca785f769b3a325ca82a9b7653afeae1b34514
