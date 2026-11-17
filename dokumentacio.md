# Void Swarm – Játékdokumentáció

A Void Swarm Pythonban, Pygame használatával készült, felülnézetes túlélőjáték.
A játékos vagy a betanított modell egy űrhajót irányít; a fegyverek automatikusan működnek.
A cél a túlélés, az ellenfelek legyőzése, az XP összegyűjtése és a hajó fejlesztése.

## Indítás és irányítás

A projekt gyökérmappájából: `python source/main.py`.
A függőségek a requirements.txt fájlban találhatók. Az ellenőrzés Python 3.14.5,
pygame-ce 2.5.8, Stable-Baselines3 2.9.2 és Gymnasium 1.4.0 környezetben futott.

| Billentyű vagy eszköz | Művelet |
|---|---|
| Enter | Játék indítása vagy új játék vereség után |
| F2 | AI-menet indítása vagy vezérlésváltás játék közben |
| WASD | Mozgás |
| Egér | A hajó elforgatása; a lövés automatikusan a legközelebbi ellenfelet célozza |
| Bal egérgomb | Játékmód, irányítás vagy fejlesztés választása |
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
| `source/ai_jatekos.py` | Gymnasium-szimuláció, PPO-tanítás és a modell futtatása |
| `source/eroforrasok.py` | Az assetek munkakönyvtártól független elérése |
| `source/entitasok.py` | Korábbi, téglalapokkal megjelenített változat; a főprogram nem használja |
| `python_teszt_kornyezet_fajlok/` | Korábbi, külön futtatható interaktív prototípusok |
| `tests/test_jatekmenet.py` | Automatikus ellenőrzések |

## Játékállapotok

- `START`: kezdőképernyő, indítás az Enter billentyűvel.
- `PLAYING`: aktív játékmenet.
- `LEVEL_UP`: a játékmenet szünetel, három fejlesztés közül lehet választani. AI módban a program 450 ms elteltével az első kártyát választja.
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

## A tanított játékos

A modell megerősítéses tanulással, a Stable-Baselines3 PPO algoritmusával készült.
Az adatforrás a Gymnasium-környezetben szimulált játékmenet. A megfigyelés
az életerőarányból, a hat legközelebbi ellenfél relatív X és Y koordinátájából
és távolságából, valamint a két fegyver időzítőjéből áll. Az értékek
normalizált, 21 elemű vektorba kerülnek. A modell nyolc mozgásirány vagy
helyben maradás közül választ. A célzást és a kártyaválasztást a játékszabályok kezelik.

A tanítás élő lépésenként 0,01, legyőzött ellenfelenként 2 pontot ad.
Egy pontnyi elvesztett életerő 0,1 ponttal csökkenti a jutalmat. A gyógyulás
ennek megfelelően növeli azt. A hajó megsemmisülése további 10 pont levonásával jár.
Egy menet legfeljebb 18 000 lépésig, azaz 300 szimulált másodpercig tart.

A csomagolt modell a `source/void_swarm_ppo.zip` fájlban található.
A `source/tanitas_naplo.json` 501 760 lépést és 375 befejezett epizódot rögzít.
A modell a játék menüjéből vagy a `python source/ai_jatekos.py --mod jatsszon`
paranccsal kipróbálható. A `--mod tanit` módban a tanítás a forrásmappába
írja a modellt és a naplót, ezért új tanítás előtt érdemes megőrizni a leadott példányt.

### Külön tesztmenetek

Mindhárom vezérlés 20 menetet játszott a javított, 800 × 600 képpontos szimulációban,
azonos 101–120 kezdőmagokkal. A PPO a legvalószínűbb műveletet választotta,
a véletlen vezérlés lépésenként egyenletesen sorsolt a kilenc akcióból.
Az összehasonlítás a mentett modellt használta.

| Vezérlés | Átlagos túlélés | Túlélési idő szórása | Átlagosan legyőzött ellenfelek |
|---|---:|---:|---:|
| PPO | 37,23 s | 10,74 s | 49,95 |
| Véletlen mozgás | 13,02 s | 2,06 s | 13,70 |
| Helyben állás | 12,69 s | 1,31 s | 13,15 |

A PPO ebben a mérésben tovább élt és több ellenfelet győzött le mindkét
viszonyítási alapnál. A tesztmenetek a szimulációban futottak. A Full HD
játékban az ellenfelek és az akadályok más méretű látótér alapján jelennek meg.
A betanított modell a menüből és az F2 billentyűvel is elérhető a tényleges játékban.
