# Void Swarm – Játékdokumentáció

A Void Swarm Pythonban, Pygame használatával készült, felülnézetes túlélőjáték.
A játékos egy űrhajót irányít; a fegyverek automatikusan működnek.
A cél a túlélés, az ellenfelek legyőzése, az XP összegyűjtése és a hajó fejlesztése.

## Indítás és irányítás

A projekt gyökérmappájából: `python source/main.py`.
A futtatáshoz Python és Pygame szükséges. Az ellenőrzések Python 3.14.5 és
pygame-ce 2.5.8 használatával futottak.

| Billentyű vagy eszköz | Művelet |
|---|---|
| Enter | Játék indítása vagy új játék vereség után |
| WASD | Mozgás |
| Egér | A hajó elforgatása; a lövés automatikusan a legközelebbi ellenfelet célozza |
| Bal egérgomb | Fejlesztés kiválasztása szintlépéskor |
| F11 | Váltás teljes képernyős és ablakos megjelenítés között |
| Esc | Kilépés a játékból bármelyik állapotban |

A játék felbontása 1920 × 1080 képpont, célzott képfrissítése 60 FPS.
A Pygame SCALED megjelenítése a fizikai ablak méretéhez igazítja a képet és az egérkoordinátákat.

## A program felépítése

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

## Játékállapotok

- `START`: kezdőképernyő, indítás az Enter billentyűvel.
- `PLAYING`: aktív játékmenet.
- `LEVEL_UP`: a játékmenet szünetel, három fejlesztés közül lehet választani.
- `GAME_OVER`: a hajó életereje elfogyott; az Enter új menetet indít.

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

Új ellenfél 500 ms-onként jelenik meg a képernyőn kívül, véletlenszerű oldalon,
és a hajó felé mozog. Ütközéskor eltűnik, és alaphelyzetben 15 sebzést okoz.
Ez az ütközés nem számít fegyveres győzelemnek, ezért nem ad XP-t.
Az ellenfelek mozgása előre megírt szabályt követ, nem gépi tanulás eredménye.

Akadály 4 másodpercenként jelenik meg. Legalább tíz meglévő akadálynál a legrégebbi
halványulni kezd, majd eltűnik. Az akadályok eltérítik a hajót és az ellenfeleket,
és megállítják a lövedékeket.

## Fegyverek és XP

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
