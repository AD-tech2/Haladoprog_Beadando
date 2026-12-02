# Void Swarm
Pythonban és Pygame-ben készült felülnézetes túlélőjáték. Az űrhajót
a játékos vagy egy megerősítéses tanulással betanított PPO-modell irányítja.

## Indítás és irányítás

A projekt gyökérmappájából futtatható a `python source/main.py` paranccsal.

A játék induláskor automatikusan a kijelző méretéhez igazodó, 16:9 arányú,
átméretezhető ablakban nyílik meg (minimum `800 × 500`, referencia nézet `1600 × 900`),
és a kezelőfelület, a betűméretek, valamint a kamera-nagyítás minden ablak- és
kijelzőméreten arányosan skálázódik. A sprite-ok simított, képaránytartó
átméretezéssel, a háttér az aktuális nagyításhoz igazítva csempézve jelenik meg.

- Enter: indítás / új játék.
- F2: AI-menet indítása, illetve játék közben a vezérlés átadása vagy visszavétele.
- Bal egérgomb: játékmód vagy fejlesztés kiválasztása. Az AI módban a program automatikusan az első felkínált kártyát választja.
- WASD: mozgás, egér: a hajó forgatása. A fegyverek automatikusak.
- F11: váltás natív teljes képernyő és ablak között; Esc: kilépés a játékból.
- Egy menet a hajó megsemmisülésekor vagy 2 perc aktív játék után ér véget.
  A szintlépési választóképernyő alatt az idő áll.
- Az ellenfelek lövedékkel vagy területi robbanással történő legyőzése 30 alapértékű,
  `assets/xp.png` képpel megjelenő XP-t hagy a helyükön. Felvételhez rá kell
  mozogni. Az XP-szorzó felvételkor érvényesül; új játéknál a tárgyak eltűnnek.
- A kettős tűz ritka és meneten belül egyszer szerezhető meg.
  Az XP-turbó ritka, de többször is megszerezhető.
  A szintlépés három különböző ajánlatot sorsol: a gyakori fejlesztések súlya 5,
  a ritkáké 1 (ez relatív súly, nem fix százalék).

## Telepítés

Példa Windows alatt a projekt mappájából:

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python source/main.py
```

Az ellenőrzéshez használt Python-verzió 3.14.5. Az emberi mód futtatásához
elegendő a `pygame-ce` csomag.

## Gépi tanulás és eredmények

Az F2 alapértelmezés szerint a `source/void_swarm_ppo_xp.zip` modellt indítja.
A modell 24 állapotérték alapján mozog, és 600 képponton belül érzékeli
a legközelebbi XP-tárgyat. A tanítási napló (`source/tanitas_naplo_xp.json`)
501 760 lépést és 255 befejezett menetet rögzít. A játék az új modellfájl
hiányában a korábbi, 21 állapotértékes `source/void_swarm_ppo.zip` modellre vált.

A kétperces szimulációban (20 tesztmenet, 201–220 kezdőmagok) a jelenlegi
501 760 lépéses XP-PPO modell 20/20 menetben vett fel XP-t:

- Átlagosan **66,15** XP-tárgyat gyűjtött a korábbi PPO **3,80**-as, a véletlen
  mozgás **1,35**-ös és a helyben állás **0,00**-ás átlagához képest.
- Átlagosan **70,40** ellenfelet győzött le, és **49,07 s** (±40,81 s) volt az
  átlagos túlélési ideje (4/20 menetben érte el a 2 perces időkorlátot).

Az összehasonlító mérések, ábrák (`eredmenyek/modell_osszehasonlitas.svg`,
`eredmenyek/tanitas_gorbe.svg`) és az újratanítás részletei a
[részletes dokumentációban](dokumentacio.md#az-xp-gyűjtés-ellenőrzése) olvashatók.

Az önálló AI-bemutató egyetlen menetet futtat:

```powershell
.\.venv\Scripts\python source/ai_jatekos.py --mod jatsszon
```

Az eredményábrák újragenerálása:

```powershell
.\.venv\Scripts\python source/abrak_generalasa.py
```
