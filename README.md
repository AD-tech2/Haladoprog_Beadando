# Void Swarm
Pythonban, a Pygame használatával készült felülnézetes túlélőjáték.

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

Az ellenőrzéshez használt Python-verzió 3.14.5. A mentett PPO-modell a
`source/void_swarm_ppo.zip` fájlban található. Az emberi mód csak a
`pygame-ce` csomagot igényli. Ha a modell nem tölthető be, az AI gomb jelzi,
hogy ez a mód nem érhető el.
