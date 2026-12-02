# Void Swarm
Pythonban és Pygame-ben készült felülnézetes túlélőjáték. Az űrhajót
a játékos vagy egy megerősítéses tanulással betanított PPO-modell irányítja.

## Indítás és irányítás

A projekt gyökérmappájából futtatható a `python source/main.py` paranccsal.

A játék induláskor automatikusan a kijelző méretéhez igazodó, 16:9 arányú,
átméretezhető ablakban nyílik meg (minimum `800 × 500`, referencia nézet `1600 × 900`),
és a kezelőfelület, a betűméretek, valamint a kamera-nagyítás minden ablak- és
kijelzőméreten arányosan skálázódik. A sprite-ok simított, képaránytartó
átméretezéssel, a háttér az aktuális nagyításhoz igazítva csempézve jelenik meg.

- Enter: indítás / új játék.
- F2: AI-menet indítása, illetve játék közben a vezérlés átadása vagy visszavétele.
- Bal egérgomb: játékmód vagy fejlesztés kiválasztása. Az AI módban a program automatikusan az első felkínált kártyát választja.
- WASD: mozgás, egér: a hajó forgatása. A fegyverek automatikusak.
- F11: váltás natív teljes képernyő és ablak között; Esc: kilépés a játékból.
- Egy menet a hajó megsemmisülésekor vagy 2 perc aktív játék után ér véget.
  A szintlépési választóképernyő alatt az idő áll.
- Az ellenfelek lövedékkel vagy területi robbanással történő legyőzése 30 alapértékű,
  `assets/xp.png` képpel megjelenő XP-t hagy a helyükön. Felvételhez rá kell
  mozogni. Az XP-szorzó felvételkor érvényesül; új játéknál a tárgyak eltűnnek.
- A kettős tűz ritka és meneten belül egyszer szerezhető meg.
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

## Gépi tanulás és eredmények

Az F2 alapértelmezés szerint a `source/void_swarm_ppo_xp.zip` modellt indítja.
Az újratanított modell **33 állapotérték** alapján mozog (életerőarány, 6 legközelebbi
ellenfél, 2 fegyveridőzítő, 600 px-en belüli legközelebbi XP-tárgy, valamint a
3 legközelebbi aktív akadály helye és mérete). A tanítási napló
(`source/tanitas_naplo_xp.json`) **501 760** lépést és **379** befejezett menetet
rögzít. A játék a korábbi 21 és 24 bemenetű modellekkel is kompatibilis marad.

A kétperces, `1600 × 900`-as referencia szimulációban (20 tesztmenet,
201–220 kezdőmagok) a 33 bemenetes XP+Akadály PPO modell 20/20 menetben vett fel XP-t:

- Átlagosan **37,70** XP-tárgyat gyűjtött (**5,90**-es átlagos szint), a korábbi
  21 bemenetes PPO **3,85**-ös (**1,50**-es szint), a véletlen mozgás **1,45**-ös
  és a helyben állás **0,00**-ás átlagához képest.
- Átlagosan **44,55** ellenfelet győzött le, és **34,03 s** (±29,78 s) volt az
  átlagos túlélési ideje (`2/20` menetben érte el a 2 perces időkorlátot).

Az összehasonlító mérések, ábrák (`eredmenyek/modell_osszehasonlitas.*`,
`eredmenyek/tanitas_gorbe.*`), a részletes Word-dokumentáció
([Void_Swarm_Projektdokumentacio.docx](Void_Swarm_Projektdokumentacio.docx))
és a PowerPoint-bemutató ([bemutato/Void_Swarm_Bemutato.pptx](bemutato/Void_Swarm_Bemutato.pptx))
részletei a [részletes dokumentációban](dokumentacio.md#az-xp-gyűjtés-ellenőrzése) találhatók.

Az önálló AI-bemutató egyetlen menetet futtat:

```powershell
.\.venv\Scripts\python source/ai_jatekos.py --mod jatsszon
```

Az eredményábrák és a dokumentumok újragenerálása:

```powershell
.\.venv\Scripts\python source/abrak_generalasa.py
.\.venv\Scripts\python source/dokumentumok_generalasa.py
```
