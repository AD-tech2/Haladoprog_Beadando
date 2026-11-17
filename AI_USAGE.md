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
