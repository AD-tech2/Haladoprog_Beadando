# Dokumentáció - Void Swarm

## A Projekt Architektúrája (Moduláris OOP Felépítés)
A projekt a korábbi egyetlen tesztfájlból áttért az Objektumorientált Programozás (OOP) elveire, így a kód logikailag és fizikailag is különálló fájlokra bomlott:
* **`sprite_entitasok.py`**: Tartalmazza a játéktéren lévő fizikai objektumok (Hajó, Ellenség, Lövedék) osztályait (Class). Minden entitás maga kezeli a saját világkoordinátáit, mozgáslogikáját, képfájljait és kirajzolását.
* **`ui_motor.py`**: A kezelőfelületért, a HUD sávokért (HP, XP) és a játékmenetért (Start, Játék, Szintlépés, Game Over) felelős állapotgép (State Machine).
* **`main.py`**: A központi vezérlőmag (Game Loop). Inicializálja az objektumokat, fogadja a bemeneteket (billentyűzet, egér), és összehangolja az entitások ütközéseit az UI statisztikáival.

## 1. Mozgás és Kamera
* **Világkoordináták**: A hajó valós helyzetét a `hajo.poz` 2D vektor tárolja. A WASD gombok a vektor X és Y értékeit módosítják. A `normalize()` függvény biztosítja, hogy a vektor hossza mindig 1 legyen, így az átlós mozgás nem lesz gyorsabb az egyenes haladásnál.
* **Kamera eltolás (Offset)**: A hajó vizuálisan mindig az ablak közepén marad. Ezt úgy érjük el, hogy minden képkockánál kiszámítjuk a kameraeltolást (`cam_offset_x`, `cam_offset_y`), majd a kirajzolásnál a világ összes objektumának valós pozíciójából kivonjuk ezt az értéket. A tér mozog a játékos körül, nem a játékos a képernyőn.

## 2. Ellenség raj és Lövedékek (Swarm)
* **Spawnolás**: A `pygame.time.set_timer` másodpercenként meghív egy egyedi eseményt. Ekkor a kód a kamera aktuális határain kívül generál egy új ellenséget.
* **Követési logika**: Az ellenségek és az automatikusan induló lövedékek megkapják a céljukba (hajóhoz vagy ellenséghez) mutató vektort (`cél_poz - saját_poz`). Ezt normalizálják, így az irány fix, az objektum pedig állandó, egyenletes sebességgel halad a cél felé a távolságtól függetlenül.

## 3. Ütközések (Collision)
* A játékos, az ellenségek és a lövedékek minden frissítésnél kapnak egy fizikai kiterjedést (Hitbox). Ezeket a `pygame.Rect` téglalapok adják, amelyeket dinamikusan a képek (sprite-ok) közepéhez igazítunk.
* A `colliderect()` beépített függvény figyeli a téglalapok átfedését. Ütközés esetén a főprogram (main.py) eltávolítja a megfelelő objektumot a listából, és frissíti a játékos állapotát (életerő csökkenés vagy tapasztalati pont növekedés).

## 4. Grafikus megjelenítés (Sprite-ok)
* A színes Pygame négyszögek helyét valódi képfájlok (`.png`, `.jpg`) vették át.
* A képeket a `pygame.image.load()` tölti be. A PNG képekre alkalmazott `.convert_alpha()` eljárás hardveresen optimalizálja az átlátszó (transzparens) képpontok kezelését, így a játék teljesítménye magas marad.
* A kirajzolást a `blit()` (Block Transfer) metódus végzi, ami "rábélyegzi" a memóriában lévő grafikát a képernyő megadott koordinátáira.

## 5. Dinamikus Forgatás (Célzás az egérrel)
A hajó orra folyamatosan a kurzor felé néz, amihez a kód minden képkockán szögmatematikát alkalmaz.
* **Szögszámítás**: A program kivonja egymásból a hajó eltolt képernyő-koordinátáit és az egér kurzorának aktuális helyzetét (dx, dy). Ebből a `math.atan2(-dy, dx)` inverz tangens függvény határozza meg a pontos dőlésszöget fokokban.
* **Transzformáció**: A `pygame.transform.rotate()` elforgatja a hajó képét. A pixelesedés és a grafikai torzulás (képdegradáció) elkerülése érdekében a forgatás minden alkalommal az eredeti, módosítatlan betöltött képen történik, nem pedig az előző képkockán elforgatott verzión.

## 6. Végtelenített Háttér (Tiling/Csempézés)
A valódi űr-térérzet biztosításához a háttérkép a hajó mozgásával ellentétes irányba csúszik.
* Mivel a felhasznált háttérkép véges méretű, a kamera eltolásából fakadó "leszaladást" a maradékos osztás (modulo: `%`) operátorral akadályozzuk meg.
* Az `eltolas = -cam_offset % kep_merete` formula biztosítja, hogy az eltolás értéke sosem nő a végtelenségig, hanem a kép méretének elérésekor lenullázódik.
* Egy dupla `for` ciklus (X és Y tengelyen) egymás mellé csempézve rajzolja ki a hátteret, így a játékos egy folyamatos, végtelenül ismétlődő teret lát, és sosem érheti el a pálya szélét.