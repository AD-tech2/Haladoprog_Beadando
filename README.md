# Void Swarm
Pythonban és Pygame-ben készült felülnézetes túlélőjáték. Az űrhajót
a játékos vagy egy megerősítéses tanulással betanított PPO-modell irányítja.

## Indítás és irányítás

A projekt gyökérmappájából futtatható a `python source/main.py` paranccsal.

A játék felbontása 1920 × 1080 (Full HD). Kisebb kijelzőn a Pygame a
megjelenítést a kijelzőhöz igazítja. A sprite-ok simított, képaránytartó
átméretezéssel, a háttér az eredeti felbontásában csempézve jelenik meg.

- Enter: indítás / új játék.
- F2: AI-menet indítása, illetve játék közben a vezérlés átadása vagy visszavétele.
- Bal egérgomb: játékmód vagy fejlesztés kiválasztása. Az AI módban a program automatikusan az első felkínált kártyát választja.
- WASD: mozgás, egér: a hajó forgatása. A fegyverek automatikusak.
- F11: váltás teljes képernyő és ablak között; Esc: kilépés a játékból.
- Egy menet a hajó megsemmisülésekor vagy 2 perc aktív játék után ér véget.
  A szintlépési választóképernyő alatt az idő áll.
- Az ellenfelek lövedékkel vagy területi robbanással történő legyőzése 30 alapértékű,
  `assets/xp.png` képpel megjelenő XP-t hagy a helyükön. Felvételhez rá kell
  mozogni. Az XP-szorzó felvételkor érvényesül; új játéknál a tárgyak eltűnnek.
- A kettős lövés ritka és meneten belül egyszer szerezhető meg.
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

## Gépi tanulás

Az F2 alapértelmezés szerint a `source/void_swarm_ppo_xp.zip` modellt indítja.
A modell 24 állapotérték alapján mozog, és 600 képponton belül érzékeli
a legközelebbi XP-tárgyat. A tanítási napló 120 832 lépést és 87 befejezett
menetet rögzít. A játék az új modellfájl hiányában a korábbi modellre vált.

A kétperces szimulációban az új modell 20/20 tesztmenetben vett fel XP-t.
Menetenként átlagosan 27,25 tárgyat gyűjtött a korábbi modell 3,80-as
átlagához képest. Az átlagos túlélési idő 84,78 másodpercről 28,02
másodpercre csökkent. A mérés körülményeit és az újratanítás menetét a
[részletes dokumentáció](dokumentacio.md#az-xp-gyűjtés-ellenőrzése) írja le.

Az önálló AI-bemutató egyetlen menetet futtat:

```powershell
.\.venv\Scripts\python source/ai_jatekos.py --mod jatsszon
```
