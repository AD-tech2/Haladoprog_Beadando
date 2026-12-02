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
  - A mentett PPO-modellek 20-20 menetes kiértékelése (`49,07 s`, `66,15` XP), automatikus `unittest` tesztsor futtatása, valamint több felbontáson (`800×500`, `1366×768`, `1920×1080`, `2560×1440`) végzett headless kirajzolási és átméretezési ellenőrzés.
