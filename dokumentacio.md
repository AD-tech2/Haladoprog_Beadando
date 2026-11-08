# Void Swarm – Játékdokumentáció

> *Egy 2D top-down space shooter Pygame-mel, ahol az egyetlen céled: minél tovább életben maradni az állandóan szaporodó alien hordával szemben.*

---

## Tartalomjegyzék

1. [Projektáttekintés](#1-projektáttekintés)
2. [Fájlstruktúra és modulkapcsolatok](#2-fájlstruktúra-és-modulkapcsolatok)
3. [Játékállapot-gép (State Machine)](#3-játékállapot-gép-state-machine)
4. [Game Loop folyamat](#4-game-loop-folyamat)
5. [Modulok részletes leírása](#5-modulok-részletes-leírása)
   - 5.1 [main.py](#51-mainpy)
   - 5.2 [sprite_entitasok.py](#52-sprite_entitasokpy)
   - 5.3 [fegyver_motor.py](#53-fegyver_motorpy)
   - 5.4 [ui_motor.py](#54-ui_motorpy)
   - 5.5 [entitasok.py](#55-entitasokkpy-örökség-modul)
6. [Kulcsmechanizmusok kódpéldákkal](#6-kulcsmechanizmusok-kódpéldákkal)
7. [Asset-ek](#7-asset-ek)

---

## 1. Projektáttekintés

**Void Swarm** egy Pygame-alapú 2D felülnézetes lövöldözős játék. A játékos egy űrhajót irányít végtelen, csempézett háttér felett, miközben folyamatosan érkező ellenségek ellen védekezik. A fegyverrendszer teljesen automatikus: a hajó maga céloz és lő, a játékos feladata a túlélés és a megfelelő szintlépési fejlesztések kiválasztása.

**Főbb jellemzők:**

| Tulajdonság | Részlet |
|---|---|
| Motor | Pygame 2.x |
| Nézőpont | 2D top-down, kamera követi a hajót |
| Irányítás | WASD mozgás, egér forgatás |
| Fegyverek | Automatikus projektil + AOE impulzus |
| Progresszió | XP → Szintlépés → Kártyaválasztás |
| Felbontás | 800 × 600 px |
| Célzott FPS | 60 |

---

## 2. Fájlstruktúra és modulkapcsolatok

```
Haladoprog_Beadando/
├── source/
│   ├── main.py               ← Belépési pont, game loop
│   ├── sprite_entitasok.py   ← Hajo, Ellenseg, Lovedek (sprite-os)
│   ├── fegyver_motor.py      ← FegyverKezelo (automatikus fegyverek)
│   ├── ui_motor.py           ← JatekAllapot (HUD + állapotgép)
│   └── entitasok.py          ← Régi téglalap-alapú entitások (örökség)
└── assets/
    ├── hatter.jpg            ← Csempézhető háttér
    ├── urhajo1.png           ← Játékos hajó sprite
    ├── alien1.png            ← Ellenség sprite
    └── laser.png             ← Lövedék sprite
```

```mermaid
graph TD
    main["main.py\n(game loop)"]
    sprite["sprite_entitasok.py\nHajo · Ellenseg · Lovedek"]
    fegyver["fegyver_motor.py\nFegyverKezelo"]
    ui["ui_motor.py\nJatekAllapot"]
    entitas["entitasok.py\n(örökség, nem aktív)"]

    main -->|importál| sprite
    main -->|importál| fegyver
    main -->|importál| ui
    fegyver -->|importál Lovedek| sprite
```

---

## 3. Játékállapot-gép (State Machine)

A `JatekAllapot` osztály egy egyszerű, négyállapotú state machine-t valósít meg. Az aktuális állapot vezérli, hogy mi jelenik meg a képernyőn, és milyen eseményeket fogad a rendszer.

```mermaid
stateDiagram-v2
    [*] --> START

    START --> PLAYING : ENTER lenyomása

    PLAYING --> LEVEL_UP : XP eléri a határt
    PLAYING --> GAME_OVER : HP = 0

    LEVEL_UP --> PLAYING : Kártya kiválasztása (egérkattintás)

    GAME_OVER --> PLAYING : ENTER lenyomása (újraindítás)
```

| Állapot | Leírás |
|---|---|
| `START` | Főmenü, cím megjelenítve, várakozás ENTER-re |
| `PLAYING` | Aktív játékmenet, minden logika fut |
| `LEVEL_UP` | Játék szünetel, 3 fejlesztési kártya jelenik meg |
| `GAME_OVER` | Hajó elpusztult, eredmény megjelenítve, újraindítható |

---

## 4. Game Loop folyamat

```mermaid
flowchart TD
    A["clock.tick(60)\ndt kiszámítása"] --> B["Eseménykezelés\npygame.event.get()"]
    B --> C{ui.state?}

    C -->|START / GAME_OVER| D["ENTER → reset + újraindítás"]
    C -->|PLAYING| E["SPAWN_EVENT → Ellenseg spawn"]
    C -->|LEVEL_UP| F["Egérkattintás → kártyaválasztás"]

    D --> G["Játéklogika\n(ha PLAYING és nem paused)"]
    E --> G
    F --> G

    G --> H["hajo.mozog(gombok, dt)"]
    H --> I["Ellenségek mozgása\n+ ütközésvizsgálat hajóval"]
    I --> J["fegyverek.frissit()\nprojektil + AOE logika"]
    J --> K["Renderelés"]

    K --> L["screen.fill – képernyő törlés"]
    L --> M["Háttér csempézése\n(végtelen scroll)"]
    M --> N["Ellenségek rajzolása"]
    N --> O["Lövedékek rajzolása"]
    O --> P["Hajó rajzolása"]
    P --> Q["HUD rajzolása\n(ui.rajzol)"]
    Q --> R["pygame.display.flip()"]
    R --> A
```

---

## 5. Modulok részletes leírása

### 5.1 `main.py`

A játék belépési pontja és vezérlőközpontja. Felelős az inicializálásért, az eseményhurokért és a renderelési sorrendért.

**Inicializálás:**

```python
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
```

Létrehozza az ablakot, az órát és a fő objektumokat (`JatekAllapot`, `Hajo`, `FegyverKezelo`).

**Ellenség-spawn rendszer:**

```python
SPAWN_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_EVENT, 1000)
```

Másodpercenként egyszer sül el a timer esemény. A kamera pozíciójához igazítva véletlenszerű oldalon jelenek meg az ellenségek a képernyőn kívül, így mindig a látótér peremén bukkannak fel.

**Végtelen háttér csempézése:**

```python
eltolas_x = -cam_offset_x % bg_w
eltolas_y = -cam_offset_y % bg_h

for x in range(int(eltolas_x) - bg_w, WIDTH, bg_w):
    for y in range(int(eltolas_y) - bg_h, HEIGHT, bg_h):
        screen.blit(hatter_kep, (x, y))
```

A modulo operátor biztosítja, hogy a háttér zökkenőmentesen, végtelen görgetéssel tölti ki a képernyőt bármilyen kamera-pozíciónál.

**Renderelési sorrend (mélységi rétegek):**

1. Képernyő törlése (`screen.fill`)
2. Háttér csempézése
3. Ellenségek
4. Lövedékek (fegyvermotor)
5. Játékos hajó
6. HUD (mindig legfelül)

---

### 5.2 `sprite_entitasok.py`

Az aktív entitás-modul, amely valódi PNG sprite-okat tölt be és kezel. Három osztályt tartalmaz.

#### `Hajo`

A játékos által irányított űrhajó.

| Attribútum | Típus | Leírás |
|---|---|---|
| `poz` | `Vector2` | Világ-koordinátás pozíció |
| `sebesseg` | `int` | Pixel/sec mozgási sebesség (300) |
| `meret` | `int` | Sprite mérete pixelben (40) |
| `eredeti_kep` | `Surface` | Eredeti, forgatás előtti kép |

**Metódusok:**

- **`mozog(gombok, dt)`** – Normalizált Vector2 alapján mozgatja a hajót. Az átlós mozgás is egységes sebességű, mert a vektor normalizálva van.
- **`get_rect()`** – A KÖZÉPPONTTÓL számított ütközési téglalapot adja vissza (a sprite közepe = `poz`).
- **`rajzol(kepernyo, cam_x, cam_y, eger_poz)`** – Az egér irányába forgatja a sprite-ot `atan2` segítségével, majd a kamera eltolásával rajzolja ki.

```python
dx, dy = eger_poz[0] - kepernyo_x, eger_poz[1] - kepernyo_y
szog = math.degrees(math.atan2(-dy, dx)) - 90
forgatott_kep = pygame.transform.rotate(self.eredeti_kep, szog)
```

Az `atan2(-dy, dx)` azért negatív `dy`-val számol, mert Pygame-ben az Y tengely lefelé nő, míg a matematikai konvenció szerint felfelé.

#### `Ellenseg`

Az automatikusan mozgó ellenséges egység.

| Attribútum | Típus | Leírás |
|---|---|---|
| `poz` | `Vector2` | Világ-koordinátás pozíció |
| `sebesseg` | `int` | Pixel/sec (150) |
| `meret` | `int` | Sprite mérete pixelben (30) |
| `kep` | `Surface` | Alien sprite |

**Metódusok:**

- **`mozog(cel_poz, dt)`** – Mindig a hajó (`cel_poz`) felé normalizált irányban halad. Egyszerű, de hatékony üldözési AI.
- **`get_rect()`** – Középpontos ütközési téglalap.
- **`rajzol(kepernyo, cam_x, cam_y)`** – Kamera-eltolással rajzol, sprite közepe = `poz`.

#### `Lovedek`

Az automatikusan kilőtt lövedék.

| Attribútum | Típus | Leírás |
|---|---|---|
| `poz` | `Vector2` | Aktuális pozíció |
| `irany` | `Vector2` | Normalizált irányvektpr |
| `sebesseg` | `int` | Pixel/sec (600) |
| `meret` | `int` | Sprite mérete (10) |
| `kep` | `Surface` | Lézer sprite |

**Metódusok:**

- **`mozog(dt)`** – `poz += irany * sebesseg * dt` – egyenes vonalú mozgás.
- **`get_rect()`** – Középpontos ütközési téglalap.
- **`rajzol(kepernyo, cam_x, cam_y)`** – Kamera-eltolással rajzol.

---

### 5.3 `fegyver_motor.py`

A `FegyverKezelo` osztály kezeli a játékos összes fegyverét, teljesen automatikusan. A `main.py` csak egyetlen metódust hív rajta: `frissit()`.

#### `FegyverKezelo`

| Attribútum | Értéke | Leírás |
|---|---|---|
| `projektil_cooldown` | 1000 ms | Lövedék-tüzelési sebesség |
| `aoe_cooldown` | 3000 ms | AOE impulzus ismétlési ideje |
| `aoe_sugar` | 120 px | AOE robbanás hatósugara |
| `lovedekek` | lista | Aktív `Lovedek` objektumok |
| `aoe_aktiv_kockak` | int | Hány képkockáig látható az AOE vizuál |

**`frissit(aktualis_ido, dt, hajo_poz, ellensegek, ui)`**

Ez a metódus minden képkockán lefut, és három feladatot végez:

1. **Projektil tüzelés** – Ha letelt a cooldown és van ellenség, megkeresi a legközelebbit, és lövedéket indít felé:

```python
legkozelebbi = min(ellensegek, key=lambda e: hajo_poz.distance_to(e.poz))
irany = legkozelebbi.poz - hajo_poz
if irany.length() > 0:
    self.lovedekek.append(Lovedek(hajo_poz, irany.normalize()))
```

2. **AOE impulzus** – 3 másodpercenként az összes 120 pixelre lévő ellenséget elpusztítja, és aktiválja a vizuális effektet:

```python
for e in ellensegek[:]:
    if hajo_poz.distance_to(e.poz) <= self.aoe_sugar:
        ellensegek.remove(e)
        ui.kill_count += 1
        ui.add_xp(30)
```

> [!NOTE]
> Az `ellensegek[:]` másolaton iterálunk, hogy a lista módosítása közben ne kapjunk hibát.

3. **Lövedék-frissítés** – Minden lövedék mozog, és törlődik ha eltalált valamit, vagy túl messzire ment (1000 px):

```python
if talalat or lov.poz.distance_to(hajo_poz) > 1000:
    self.lovedekek.remove(lov)
```

**`rajzol(kepernyo, cam_x, cam_y, hajo_poz)`**

Kirajzolja az összes lövedéket, majd ha az AOE vizuál aktív, egy kék kört rajzol a hajó köré (15 képkockán át halványul ki a számlálóval):

```python
if self.aoe_aktiv_kockak > 0:
    pygame.draw.circle(kepernyo, (100, 200, 255), (kepernyo_x, kepernyo_y), self.aoe_sugar, 3)
    self.aoe_aktiv_kockak -= 1
```

---

### 5.4 `ui_motor.py`

A `JatekAllapot` osztály kettős szerepet tölt be: egyrészt az állapotgép vezérlője, másrészt a teljes HUD kezelője.

#### `JatekAllapot`

**Attribútumok:**

| Attribútum | Leírás |
|---|---|
| `state` | Aktuális játékállapot (`"START"`, `"PLAYING"`, `"LEVEL_UP"`, `"GAME_OVER"`) |
| `paused` | Bool – szünetel-e a játéklogika |
| `hp / max_hp` | Életerő (indul: 100/100) |
| `xp / max_xp` | Tapasztalat (indul: 0/100) |
| `level` | Aktuális szint (indul: 1) |
| `kill_count` | Legyőzött ellenségek száma |
| `elapsed_time` | Eltelt játékidő ms-ban (szüneteket kivonva) |
| `cards` | 3 `pygame.Rect` – a szintlépési kártyák pozíciói |

**Metódusok:**

- **`reset()`** – Visszaállítja az összes statisztikát és `"PLAYING"` állapotba vált. Az időmérőt is nullázza.

- **`add_xp(ertek)`** – XP-t ad hozzá. Ha az XP eléri a határt, `"LEVEL_UP"` állapotba vált és szünetelteti a játékot.

```python
def add_xp(self, ertek):
    self.xp += ertek
    if self.xp >= self.max_xp:
        self.state = "LEVEL_UP"
        self.paused = True
        self.pause_start_time = pygame.time.get_ticks()
```

- **`sebzodik(ertek)`** – Csökkenti az életerőt. Ha eléri a 0-t, `"GAME_OVER"` állapotba vált.

- **`kattintas_kezeles(mouse_pos)`** – `"LEVEL_UP"` állapotban ellenőrzi, hogy a kattintás valamelyik kártyán történt-e. Ha igen:
  - XP csökkentve a maximum értékkel (overflow megmarad)
  - Következő szint XP-határa 20%-kal nő
  - Szint növekszik
  - HP-t 20-szal gyógyítja (maximum erejéig)
  - Szünetelt idő hozzáadódik a `total_paused_time`-hoz

```python
self.xp = self.xp - self.max_xp
self.max_xp = int(self.max_xp * 1.2)
self.level += 1
self.hp = min(self.hp + 20, self.max_hp)
self.total_paused_time += pygame.time.get_ticks() - self.pause_start_time
```

- **`frissit_ido()`** – Kiszámítja az eltelt valós játékidőt, szüneteket kivonva:

```python
self.elapsed_time = pygame.time.get_ticks() - self.start_ticks - self.total_paused_time
```

- **`rajzol(screen)`** – Állapottól függően eltérő UI-t rajzol:

| Állapot | Megjelenített elemek |
|---|---|
| `START` | Cím szöveg középen |
| `PLAYING` | XP sáv, HP sáv, Idő + Kill számláló |
| `LEVEL_UP` | PLAYING UI + sötét overlay + 3 kártya |
| `GAME_OVER` | PLAYING UI + Game Over szöveg |

---

### 5.5 `entitasok.py` (örökség-modul)

Ez a modul a projekt korai fejlesztési fázisából maradt. Téglalap alapú, sprite nélküli implementációkat tartalmaz ugyanazokra az entitásokra (`Hajo`, `Ellenseg`, `Lovedek`), amelyeket a `sprite_entitasok.py` váltott fel.

> [!WARNING]
> Az `entitasok.py` nincs importálva a főprogramba, és aktívan nem kerül felhasználásra. Referencia- és összehasonlítási célból maradt a projektben.

**Főbb különbségek a sprite-os verziótól:**

| Tulajdonság | `entitasok.py` | `sprite_entitasok.py` |
|---|---|---|
| Megjelenítés | `pygame.draw.rect()` | `surface.blit()` PNG |
| Hajo forgatás | Nincs | `math.atan2` + `pygame.transform.rotate` |
| `Lovedek` | Megtartja `indulo_poz`-t | Nincs `indulo_poz` |
| `get_rect` | Bal felső sarktól | Középponttól |

---

## 6. Kulcsmechanizmusok kódpéldákkal

### Kamera-rendszer

A játék world-space koordinátákat használ. A kamera eltolása (`cam_offset`) minden képkockán újraszámolódik a hajó pozíciójából:

```python
cam_offset_x = hajo.poz.x - WIDTH / 2 + 20
cam_offset_y = hajo.poz.y - HEIGHT / 2 + 20
```

Egy világ-pozíció képernyő-pozícióvá alakítása:

```python
kepernyo_x = vilag_x - cam_offset_x
kepernyo_y = vilag_y - cam_offset_y
```

### Delta-time alapú mozgás

Minden mozgás `dt`-vel (másodpercben mért képkocka-idő) van skálázva, így a játék framerate-független:

```python
dt = clock.tick(60) / 1000.0  # ms → s
self.poz += move.normalize() * self.sebesseg * dt
```

Ha a gép 30 FPS-en fut, `dt ≈ 0.033`, ha 60 FPS-en, `dt ≈ 0.016` – a megtett út azonos marad.

### Ellenség-spawn a képernyő peremén

Az ellenségek a kamera aktuális látóterének peremén kívül jelennek meg, mindig a játékos "látóköre" alapján:

```python
cam_x, cam_y = hajo.poz.x - WIDTH / 2, hajo.poz.y - HEIGHT / 2
side = random.choice([1, 2, 3, 4])
if side == 1:   pos = (cam_x + random.randint(0, WIDTH), cam_y - 50)         # felső
elif side == 2: pos = (cam_x + random.randint(0, WIDTH), cam_y + HEIGHT + 50) # alsó
elif side == 3: pos = (cam_x - 50, cam_y + random.randint(0, HEIGHT))         # bal
else:           pos = (cam_x + WIDTH + 50, cam_y + random.randint(0, HEIGHT)) # jobb
```

### XP-rendszer és szintlépési overflow

Ha a játékos több XP-t kap mint amennyi kell a szintlépéshez, a felesleg átviszi a következő szintre:

```python
self.xp = self.xp - self.max_xp  # nem nulláz, csak kivonja
self.max_xp = int(self.max_xp * 1.2)
```

---

## 7. Asset-ek

Az összes vizuális erőforrás az `assets/` mappában található:

| Fájl | Felhasználás | Megjegyzés |
|---|---|---|
| `hatter.jpg` | Végtelen scrollozó háttér | Csempézhető, tileable textúra |
| `urhajo1.png` | Játékos hajó | Átlátszó háttér (alpha), felfelé mutató sprite |
| `alien1.png` | Ellenség | Átlátszó háttér (alpha) |
| `laser.png` | Lövedék | Átlátszó háttér (alpha), kis méret |

> [!TIP]
> A `urhajo1.png` sprite alapértelmezetten felfelé kell mutasson (12 óra irány), mivel a forgatási kód `- 90` fokot von le az `atan2` eredményéből, hogy ezt kompenzálja.

> [!NOTE]
> Az asset fájlok elérési útja relatív a `source/` mappához képest (`../assets/`), ezért a játékot a `source/` mappából kell futtatni.
