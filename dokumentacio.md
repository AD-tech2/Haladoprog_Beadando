Dokumentáció - Void Swarm

Játéktér és Entitások (arena_test.py)

A Modul Célja
A kód egy végtelenített tesztkörnyezetet valósít meg, ahol a játékos (lovag) szabadon mozoghat, miközben a képernyőn kívülről folyamatosan érkező ellenségek (raj) veszik üldözőbe. A megjelenítés kizárólag Pygame négyszögekre (Rect) épül.

1. Mozgás és Kamera

Világkoordináták: A lovag helyzetét a knight_pos vektor tárolja. A WASD gombok a vektor X és Y értékeit módosítják. A normalize() függvény biztosítja, hogy az átlós mozgás ne legyen gyorsabb az egyenesnél.

Kamera eltolás (Offset): A lovag vizuálisan mindig az ablak közepén marad. Ezt úgy érjük el, hogy kiszámítjuk a kameraeltolást (cam_offset), majd a kirajzolásnál minden objektum valós pozíciójából kivonjuk ezt az értéket. A tér mozog a játékos körül, nem a játékos a képernyőn.

2. Ellenség raj (Swarm)

Spawnholás: A pygame.time.set_timer másodpercenként meghív egy egyedi eseményt. Ekkor a kód a kamera aktuális határain kívül generál egy új piros négyzetet.

Követési logika: Az ellenség minden képkockán megkapja a célba (lovaghoz) mutató vektort (knight_pos - enemy_pos). Ezt normalizálja (hosszát 1-re csökkenti), így az ellenség állandó, egyenletes sebességgel halad a játékos felé a távolságtól függetlenül.

3. Ütközések (Collision)

A játékos és az ellenségek minden frissítésnél kapnak egy fizikai kiterjedést (pygame.Rect).

A colliderect() beépített függvény figyeli a lovag (40x40) és az ellenségek (30x30) téglalapjainak átfedését. Ütközés esetén azonnal lefut a konzolos "Sebződés!" kiíratás.