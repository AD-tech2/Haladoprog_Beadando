# Haladoprog_Beadando
Python-ban a pygame használatával egy egyszerű játék készítése

## Indítás és irányítás

A projekt gyökérmappájából: `python source/main.py` (Pygame szükséges).

- ENTER: indítás / új játék.
- WASD: mozgás, egér: a hajó forgatása. A fegyverek automatikusak.
- F11: váltás teljes képernyő és ablak között; ESC: vissza ablakba.
- Az ellenségek lövedékkel vagy AOE-val történő legyőzése 30 alapértékű,
  `assets/xp.png` képpel megjelenő XP-t hagy a helyükön. Felvételhez rá kell
  mozogni. Az XP-szorzó felvételkor érvényesül; új játéknál a tárgyak eltűnnek.
- A kettős lövés ritka és meneten belül egyszer szerezhető meg.
  Az XP Turbó ritka, de többször is megszerezhető.
  A szintlépés három különböző ajánlatot sorsol: a gyakori fejlesztések súlya 5,
  a ritkáké 1 (ez relatív súly, nem fix százalék).
