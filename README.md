# Void Swarm
Pythonban, a Pygame használatával készült felülnézetes túlélőjáték.

## Indítás és irányítás

A projekt gyökérmappájából: `python source/main.py` (Pygame szükséges).

A játék felbontása 1920 × 1080 (Full HD). Kisebb kijelzőn a Pygame a
megjelenítést a kijelzőhöz igazítja. A sprite-ok simított, képaránytartó
átméretezéssel, a háttér az eredeti felbontásában csempézve jelenik meg.

- Enter: indítás / új játék.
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
.\.venv\Scripts\python -m pip install pygame-ce==2.5.8
.\.venv\Scripts\python source/main.py
```

Az ellenőrzött környezet Python 3.14.5 és pygame-ce 2.5.8. A gépi tanulási rész
függőségeit a végleges megoldás alapján kell majd hozzáadni.
