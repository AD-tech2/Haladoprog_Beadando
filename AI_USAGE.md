## Codex / OpenAI

- Feladatok: gépi tanulási lehetőségek áttekintése.
- Példák a felhasználói kérésekre: „Hogy lehetne egy ilyen feladatba beleépíteni a
  gépi tanulást?”; „Szeretnénk elérni azt, hogy a XP az ellenfelekből essen ki”;
  „Változtasd meg a játék felbontását 1920x1080p-re”; „Javítsd a nyelvi hibákat”.
- Generatív MI készítette a hátteret.

## XP-gyűjtő modell és időkorlát

A felhasználói próba során az AI nem vett fel XP-t. A kérés az XP-gyűjtés
javítására és a menetek kétperces korlátozására vonatkozott.

A Codex hozzáadta az XP-tárgy helyét a PPO megfigyeléséhez, módosította a
jutalmazást, beépítette a kétperces időkorlátot, és betanította az új modellt.
Az ellenőrzés során vezérlésenként 20 szimulációs menetet és az új modellel
három próbamenetet futtatott a főprogramban. Külön ellenőrizte a 120
másodperces határt. A mérések a [játékdokumentációban](dokumentacio.md#az-xp-gyűjtés-ellenőrzése)
olvashatók.

## Gemini

- Feladatok: a játék alapmechanikáinak (mozgás, kamera, vektoros követés) megtervezése, a különálló tesztfájlok objektumorientált (OOP) modulokká alakítása és integrálása, grafikai elemek (sprite-ok, forgatás, végtelenített háttér) bekötése, hibakeresés, valamint a projekt dokumentációjának elkészítése.
- Példák a felhasználói kérésekre: „ezt kell hogy megcsináljam mondd el nekem hogy hogy csináljam”; „olyat nem lehet csinálni, hogy ne kelljen mindig újra írni a maint, hogy elég ha csak a saját fejlesztő fájlunkat változtatjuk?”; „van egy probléma, most olyan mintha nem mozogna semmi, a háttérkép csak áll egy helyben”; „valami nem jó valahol, ilyen lövedék nyomokat hagy”; „ki tudod egészíteni a dokumentációt ezekkel amiket most csináltunk”.
- Játékcím ötletelése (*Void Swarm*) és a `dokumentacio.md` strukturálása.

### Moduláris integráció, grafika és hibajavítás

A közös munka során a két fejlesztő önálló tesztfájljait (játéktér, RPG UI és fegyverrendszer) a Gemini segítségével egységes, moduláris OOP architektúrába (`sprite_entitasok.py`, `ui_motor.py`, `fegyver_motor.py`, `main.py`) szerveztük át, így a főprogram módosítása nélkül is fejleszthetők maradtak az egyes elemek.

A grafikai bővítés során a geometriai formákat lecseréltük a saját `assets` mappában lévő képekre, beépítettük az egérkurzor felé történő forgatást, valamint a maradékos osztáson alapuló végtelenített háttércsempézést (tiling). A tesztelés közben felmerülő hibák (importálási `ModuleNotFoundError` mappaszerkezet miatt, illetve a főciklusban duplikált renderelésből adódó „megfagyott” lövedékek) javítása szintén a Gemini közreműködésével történt.