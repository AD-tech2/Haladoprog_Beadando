# Void Swarm – Játékdokumentáció

A Void Swarm Pythonban, Pygame használatával készült, felülnézetes túlélőjáték.
A játékos vagy a betanított modell egy űrhajót irányít; a fegyverek automatikusan működnek.
A cél a túlélés, az ellenfelek legyőzése, az XP összegyűjtése és a hajó fejlesztése.

## Indítás és irányítás

A projekt gyökérmappájából: `python source/main.py`.
A függőségek a `requirements.txt` fájlban találhatók. Az ellenőrzés Python 3.14.5,
`pygame-ce` 2.5.8, Stable-Baselines3 2.9.2 és Gymnasium 1.4.0 környezetben futott.

| Billentyű vagy eszköz | Művelet |
|---|---|
| Enter | Játék indítása vagy új menet az eredményképernyőről |
| F2 | AI-menet indítása vagy vezérlésváltás játék közben |
| WASD | Mozgás |
| Egér | A hajó elforgatása; a lövés automatikusan a legközelebbi ellenfelet célozza |
| Bal egérgomb | Játékmód, irányítás vagy fejlesztés választása |
| F11 | Váltás natív teljes képernyős és átméretezhető ablakos megjelenítés között |
| Esc | Kilépés a játékból bármelyik állapotban |

A játék induláskor lekérdezi az asztal felbontását, és egy legfeljebb `1600 × 900`
képpontos, 16:9 arányú, átméretezhető ablakban indul (alsó korlát: `800 × 500`).
A teljes képernyős mód (`F11`) a kijelző natív felbontását használja.
A kamera nagyítása (`vilag_zoom`) a `1600 × 900`-as referencia nézethez igazodik,
a kezelőfelület (`JatekAllapot.atmeretezes`) pedig a képernyőmérettel arányosan
skálázza a betűméreteket, a HUD-ot, a gombokat és a fejlesztési kártyákat.
A célzott képfrissítés 60 FPS; a szimuláció belső játéktere `1920 × 1080` képpont.

## A program felépítése

| Fájl | Feladat |
|---|---|
| `source/main.py` | Inicializálás, eseménykezelés, átméretezés, főciklus és megjelenítés |
| `source/sprite_entitasok.py` | Hajó, ellenfél, lövedék, akadály, felvehető XP és képgyorsítótár |
| `source/fegyver_motor.py` | Automatikus fegyverek, találatok, XP-tárgyak létrehozása |
| `source/ui_motor.py` | Játékállapot, életerő, XP, szintlépés és reszponzív kezelőfelület |
| `source/upgrades.py` | Fejlesztések, súlyozott sorsolás és hatások alkalmazása |
| `source/ai_jatekos.py` | Gymnasium-szimuláció, PPO-tanítás és a modell futtatása |
| `source/jatek_beallitasok.py` | Közös szimulációs konstansok és reszponzív ablak-/kamerasegédfüggvények |
| `source/eroforrasok.py` | Az assetek munkakönyvtártól független elérése |
| `source/abrak_generalasa.py` | Eredményábrák (SVG) reprodukálható generálása |
| `eredmenyek/` | Generált összehasonlító és tanítási eredményábrák |
| `python_teszt_kornyezet_fajlok/` | Korábbi, külön futtatható interaktív prototípusok |
| `tests/test_jatekmenet.py` | Automatikus egység- és megjelenítési tesztek |

## Játékállapotok

- `START`: kezdőképernyő, indítás az Enter billentyűvel vagy kattintással.
- `PLAYING`: aktív játékmenet.
- `LEVEL_UP`: a játékmenet szünetel, három fejlesztés közül lehet választani. AI módban a program 450 ms elteltével az első kártyát választja.
- `GAME_OVER`: a hajó életereje elfogyott, vagy eltelt 120 másodperc aktív játékidő.
  Ha a hajó eléri a határt, az eredményképernyő sikeres túlélést jelez.
  Az Enter vagy az újraindító gombok új menetet indítanak. A szintlépés alatti szünet nem fogyasztja a játékidőt.

Az Esc minden állapotban bezárja a játékot. Az F11 és az ablak átméretezése minden állapotban használható.
Új menetben a hajó, a fegyverek, az ellenfelek, az akadályok és a földön maradt XP is alaphelyzetbe kerül.

## Mozgás, kamera és megjelenítés

A mozgás másodpercben mért időlépéssel (`dt`, legfeljebb `0,05 s` képkockánként) számol.
Az átlós mozgás irányvektora normalizált, ezért nem gyorsabb az egyenes mozgásnál.
A hajó kezdősebessége 180 képpont/s, az ellenfeleké 150 képpont/s.

A kamera a hajó közepét követi; a látható világterületet az ablakméret és a
`vilag_zoom` nagyítás határozza meg (`kamera_eltolas`). A háttér és a sprite-ok
az aktuális nagyításra skálázva, gyorsítótárazva jelennek meg; a hajó és a forgó
akadályok szűrt forgatást használnak, a lövedék képe pedig a haladási irányba fordul.

## Ellenfelek és akadályok

Új ellenfél 500 ms-onként jelenik meg a látható világterületen kívül, véletlenszerű oldalon,
és a hajó felé mozog. Ütközéskor eltűnik, és alaphelyzetben 15 sebzést okoz.
Ez az ütközés nem számít fegyveres győzelemnek, ezért nem ad XP-t.
Az ellenfelek mozgása előre megírt szabályt követ, nem gépi tanulás eredménye.

Akadály 4 másodpercenként jelenik meg. Legalább tíz meglévő akadálynál a legrégebbi,
még nem halványuló akadály halványulni kezd, majd eltűnik. Az akadályok eltérítik
a hajót és az ellenfeleket, és megállítják a lövedékeket.

## Fegyverek és XP

A lövedékfegyver alaphelyzetben 1000 ms-onként lő a legközelebbi ellenfél felé.
A lövedék kezdősebessége 600 képpont/s. Találatkor, akadálynak ütközéskor vagy
a hajótól 1000 képpontnál távolabb kerülve eltűnik.

A területi robbanás alaphelyzetben 3 másodpercenként aktiválódik, és a hajó
120 képpontos környezetében lévő ellenfeleket pusztítja el. A vizuális jelzés
15 frissítési lépésen át látható. A fegyverek időzítése a szintlépési szünetet nem számítja bele.

Minden fegyverrel legyőzött ellenfél helyén egy 30 alapértékű XP-tárgy marad,
az `assets/xp.png` képével. XP csak a tárgy érintésével szerezhető.
A felvétel pillanatában érvényes XP-szorzó módosítja a kapott mennyiséget (egészre kerekítve).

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
| Gépágyú | Lövések közötti idő −100 ms, minimum 150 ms |
| Nagy robbanás | Robbanási sugár +40 képpont |
| Gyors robbanás | Robbanások közötti idő −1 s, minimum 0,5 s |
| Kettős tűz | Két párhuzamos lövedék; ritka, menetenként egyszer szerezhető meg |
| Hiperlövedék | Lövedéksebesség +150 képpont/s |
| XP-turbó | XP-szorzó +0,5; ritka, többször is megszerezhető |
| Páncélzat | Találatonkénti sebzés −5, minimum 1 |

A sorsolás három különböző fejlesztést ajánl fel. A gyakori fejlesztések súlya 5,
a ritkáké 1. Ezek relatív súlyok, nem rögzített megjelenési százalékok.
A már megszerzett kettős tűz kikerül a kínálatból az adott menet végéig.

## Assetek

Az `assets/` mappa tartalmazza a hátteret (`hatter.jpg`), a hajót (`urhajo1.png`),
az ellenfelet (`alien1.png`), a lövedéket (`laser.png`), az XP-t (`xp.png`), valamint
az akadályok képeit (`aszteroida.png`, `aszteroida2.png`, `urszemetke.png`, `gazfelho.png`).
A simított megjelenítés az eredeti fájlok részletességét nem növeli.

## Ellenőrzés

Az automatikus tesztek futtatása:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```

A tesztek az XP keletkezését és felvételét, az XP-szorzót, az egyszeri fejlesztést,
a sorsolási súlyokat, a többszörös szintlépést, a halál állapotát, a fegyverfejlesztéseket,
a különböző felbontású HUD/kártyaelrendezést, a zoom-számítást és az AI-modell betöltését
ellenőrzik.

## A tanított játékos

A modell megerősítéses tanulással, a Stable-Baselines3 PPO algoritmusával készült.
Az adatforrás a `VoidSwarmEnv` Gymnasium-környezetben szimulált játékmenet
(`1600 × 900`-as referencia spawn-kerettel, egyezően a főprogrammal).
A megfigyelés az életerőarányból, a hat legközelebbi ellenfél relatív X és Y koordinátájából
és távolságából, valamint a két fegyver időzítőjéből áll. Az értékek
normalizált `[-1, 1]` tartományú vektorba kerülnek. Az XP-t gyűjtő modell további három értéket kap:
a legközelebbi, 600 képponton belüli XP-tárgy relatív X és Y koordinátáját,
valamint azt, hogy van-e ilyen tárgy (24 elem). A továbbfejlesztett környezet
a 3 legközelebbi, 600 képponton belüli aktív akadály relatív X, Y koordinátáját és méretét is
hozzáfűzi a vektor végéhez (összesen 33 elem), miközben az `AIKezelo` a korábbi 21 és 24 elemű
modellekkel is kompatibilis marad. A modell nyolc mozgásirány vagy
helyben maradás közül választ. A célzást és a kártyaválasztást a játékszabályok kezelik.

A tanítás élő lépésenként 0,01, legyőzött ellenfelenként 2 pontot ad.
Egy pontnyi ténylegesen elszenvedett életerő-veszteség 0,1 ponttal csökkenti a jutalmat
(a szintlépéses gyógyítás nem ad plusz bónuszt).
A hajó megsemmisülése további 10 pont levonásával jár.
A felvett XP-tárgy 4 jutalompontot ér. A modell a megfigyelt tárgyhoz való
közeledésért képpontonként 0,04 pontot kap, távolodáskor ugyanennyit veszít.
Egy menet legfeljebb 7200 lépésig, azaz 120 szimulált másodpercig tart.

A játék az XP-t és akadályokat figyelő `source/void_swarm_ppo_xp.zip` modellt és
annak 33 elemű bemenetét használja (az `AIKezelo` a korábbi 21 és 24 elemű
modellekkel is kompatibilis marad). A tanítási napló a `source/tanitas_naplo_xp.json` fájlban
található. Ha az új modellfájl hiányzik, a játék a korábbi, 21 elemű bemenetű
`source/void_swarm_ppo.zip` modellt tölti be.
A modell a játék menüjéből vagy a `python source/ai_jatekos.py` (`--mod jatsszon`)
paranccsal kipróbálható; a részletes tanítási lépéseket az [AI tanítási útmutató](ai_tanitas_utmutato.md) írja le.

### Tanítási beállítások és napló

A használt PPO-modell két, egyenként 128 egységből álló rejtett réteget
használ (`learning_rate=3e-4`, `n_steps=2048`, `batch_size=64`, `gamma=0.99`).
A mentett `source/void_swarm_ppo_xp.zip` modell `501 760` tanítási lépés
(`379` befejezett epizód) eredménye. A `source/tanitas_naplo_xp.json` napló az
utolsó 100 epizód (280–379.) részletes adatait tárolja, amelyek átlaga `231,18`
jutalom és `21,70` felvett XP-tárgy (`1455,19` lépés), és `2` menet érte el a teljes
2 perces (`7200` lépéses) túlélést.

![Tanítási görbe](eredmenyek/tanitas_gorbe.svg)

Újratanítás elindítása (felülírja a modellfájlt és a naplót):

```powershell
.\.venv\Scripts\python source/ai_jatekos.py --mod tanit --lepesek 500000
```

### Az XP-gyűjtés ellenőrzése

Mind a négy vezérlést húsz azonos, 201–220 kezdőmaggal indított menetben
értékeltük a kétperces, `1600 × 900`-as referencia szimulációs környezetben
(determinisztikus PPO-döntésekkel, a véletlen vezérlés lépésenként egyenletesen
sorsolt a kilenc akcióból):

| Vezérlés | Átlagos túlélés | Szórás | Átlagos legyőzött ellenfél | Átlagos felvett XP-tárgy | Átlagos szint | XP > 0 menetek | 2 percet elérő menetek |
|---|---:|---:|---:|---:|---:|---:|---:|
| XP+Akadály PPO (33 bemenet) | 34,03 s | 29,78 s | 44,55 | 37,70 | 5,90 | 20/20 | 2/20 |
| Korábbi PPO (21 bemenet) | 75,43 s | 26,50 s | 95,40 | 3,85 | 1,50 | 20/20 | 2/20 |
| Véletlen mozgás | 16,55 s | 2,07 s | 16,90 | 1,45 | 1,05 | 15/20 | 0/20 |
| Helyben állás | 16,18 s | 1,72 s | 16,30 | 0,00 | 1,00 | 0/20 | 0/20 |

![Vezérlések összehasonlítása](eredmenyek/modell_osszehasonlitas.svg)

#### Az eredmények értelmezése

- **XP-gyűjtés és fejlődés vs. túlélés kompromisszuma:** A korábbi PPO (21 bemenet)
  kizárólag az ellenfelek elkerülését tanulta meg, ezért tovább maradt életben
  (75,43 s), de alig vett fel XP-t (3,85 db/menet, átl. 1,50-es szint). Az új,
  33 bemenetes XP+Akadály PPO az XP-tárgyak felkutatása miatt közel 10-szer annyi
  XP-t gyűjt (**37,70** db/menet, **5,90**-es átlagos szint), miközben gyakrabban
  vállal kockázatot az ellenfelek közelében.
- **Teljes időkorlát és alapvonalak felülmúlása:** Mindkét PPO-modell 2/20
  menetben teljesítette a 2 perces (7200 lépéses) határt, és az új modell több mint
  kétszer tovább él a véletlen mozgásnál (16,55 s) és a helyben állásnál (16,18 s),
  miközben 26-szor több XP-t gyűjt a véletlen mozgásnál.
- **Szimulációs környezet egységesítése:** A korábbi 1920×1080-as spawn-kerethez
  képest az egységesített 1600×900-as referencia térben a kisebb kezdőtávolságok
  miatt intenzívebb a nyomás az ügynökön, ami pontosabban tükrözi a tényleges játékélményt.
