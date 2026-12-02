# Mesterséges intelligencia használatának dokumentációja

## Codex / OpenAI

- **Feladat:** Gépi tanulási lehetőségek áttekintése, XP-gyűjtő PPO-modell és kétperces időkorlát megvalósítása, nyelvi és felbontásbeli finomítások.
- **Fontosabb promptok:**
  - „Hogy lehetne egy ilyen feladatba beleépíteni a gépi tanulást?”
  - „Szeretnénk elérni azt, hogy a XP az ellenfelekből essen ki”
  - „Változtasd meg a játék felbontását 1920x1080p-re”
  - „Javítsd a nyelvi hibákat”
  - XP-gyűjtés javítása és a menetek kétperces korlátozása.
- **Kapott eredmény:**
  - Generatív MI készítette a játék háttérképét (`assets/hatter.jpg`).
  - A Codex hozzáadta a legközelebbi XP-tárgy relatív helyét a PPO 24 elemű megfigyeléséhez, beépítette az XP-közeledési és felvételi jutalmazást, valamint a 120 másodperces időkorlátot.
- **Ellenőrzés és módosítás:**
  - Vezérlésenként 20 szimulációs menet és 3 főprogram-próbamenet futtatása, a 120 másodperces időhatár ellenőrzése.
  - A mérések és részletek a [játékdokumentációban](dokumentacio.md#az-xp-gyűjtés-ellenőrzése) találhatók.

## Gemini

- **Feladat:** Projektkövetelmények ellenőrzése, kódhibák és felesleges fájlok feltárása/egyszerűsítése, több képernyőméretre reszponzív megjelenítés kialakítása, eredményábrák és dokumentáció frissítése.
- **Prompt / kérés:** A projektfeladat elvárásainak ellenőrzése, hibák, felesleges vagy egyszerűsíthető részek javítása, illetve a játék felbontásának kijavítása úgy, hogy különböző képernyőméreteken is megfelelően nézzen ki.
- **Kapott eredmény:**
  - Felesleges fájlok eltávolítása (`source/entitasok.py`, ideiglenes jegyzetfájl) és `.gitignore` létrehozása.
  - Reszponzív ablakkezelés és kamera-nagyítás (`source/jatek_beallitasok.py`, `source/ui_motor.py`, `source/main.py`, `source/ai_jatekos.py`): asztalhoz igazodó kezdőméret, `VIDEORESIZE` és natív teljes képernyős `F11`, átfedésmentes skálázott HUD és fejlesztési kártyák `800×500`-tól 4K-ig.
  - Hibajavítások és egyszerűsítések: elírások javítása (`sebzes_csokkentes`), XP-kerekítés tört szorzó esetén, fejlesztési kártyaleírások szinkronizálása a kóddal (`−100 ms`, `+0,5`), AoE-gyűrű szünet alatti eltűnésének javítása, duplikált sprite-cache-ek és ismétlődő gombrajzoló/újraindító blokkok összevonása, az AI-megjelenítő `+20` kameraeltolási hibájának javítása.
  - Reprodukálható SVG eredményábrák (`source/abrak_generalasa.py`, `eredmenyek/`) generálása és dokumentáció frissítése a 501 760 lépéses modell valós mérései alapján.
- **Ellenőrzés és módosítás:**
  - A mentett PPO-modellek 20-20 menetes kiértékelése, automatikus `unittest` tesztsor futtatása, valamint több felbontáson (`800×500`, `1366×768`, `1920×1080`, `2560×1440`) végzett headless kirajzolási és átméretezési ellenőrzés.
  - Az újratanított, 33 bemenetes akadályfigyelő PPO-modell (`501 760` lépés, `379` epizód) újbóli 20-20 menetes kiértékelése (`34,03 s`, `37,70` XP, `5,90`-es átlagos szint), az `eredmenyek/` PNG és SVG ábrák + játékelőnézet generálása, valamint a [Void_Swarm_Projektdokumentacio.docx](Void_Swarm_Projektdokumentacio.docx) és [bemutato/Void_Swarm_Bemutato.pptx](bemutato/Void_Swarm_Bemutato.pptx) dokumentumok elkészítése és OOXML-ellenőrzése.

- Feladatok: a játék alapmechanikáinak (mozgás, kamera, vektoros követés) megtervezése, a különálló tesztfájlok objektumorientált (OOP) modulokká alakítása és integrálása, grafikai elemek (sprite-ok, forgatás, végtelenített háttér) bekötése, hibakeresés, valamint a projekt dokumentációjának elkészítése.
- Példák a felhasználói kérésekre: „ezt kell hogy megcsináljam mondd el nekem hogy hogy csináljam”; „olyat nem lehet csinálni, hogy ne kelljen mindig újra írni a maint, hogy elég ha csak a saját fejlesztő fájlunkat változtatjuk?”; „van egy probléma, most olyan mintha nem mozogna semmi, a háttérkép csak áll egy helyben”; „valami nem jó valahol, ilyen lövedék nyomokat hagy”; „ki tudod egészíteni a dokumentációt ezekkel amiket most csináltunk”.
- Játékcím ötletelése (*Void Swarm*) és a `dokumentacio.md` strukturálása.

### Moduláris integráció, grafika és hibajavítás

A közös munka során a két fejlesztő önálló tesztfájljait (játéktér, RPG UI és fegyverrendszer) a Gemini segítségével egységes, moduláris OOP architektúrába (`sprite_entitasok.py`, `ui_motor.py`, `fegyver_motor.py`, `main.py`) szerveztük át, így a főprogram módosítása nélkül is fejleszthetők maradtak az egyes elemek.

A grafikai bővítés során a geometriai formákat lecseréltük a saját `assets` mappában lévő képekre, beépítettük az egérkurzor felé történő forgatást, valamint a maradékos osztáson alapuló végtelenített háttércsempézést (tiling). A tesztelés közben felmerülő hibák (importálási `ModuleNotFoundError` mappaszerkezet miatt, illetve a főciklusban duplikált renderelésből adódó „megfagyott” lövedékek) javítása szintén a Gemini közreműködésével történt.