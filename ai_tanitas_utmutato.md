# Void Swarm – AI tanítási útmutató

A parancsokat a projekt gyökérmappájából érdemes futtatni (a `.venv` aktiválása után vagy közvetlenül a `.venv\Scripts\python` használatával).

### Gyors próba vagy alap tanítás (`200 000` lépés)

```powershell
.\.venv\Scripts\python source/ai_jatekos.py --mod tanit
```

### Ajánlott teljes tanítás (`500 000` lépés)

Félmillió lépés CPU-n jellemzően néhány percet vesz igénybe, és már stabil XP-gyűjtő, akadálykerülő és túlélő viselkedést eredményez:

```powershell
.\.venv\Scripts\python source/ai_jatekos.py --mod tanit --lepesek 500000
```

> **Fontos:** Alapértelmezés szerint a `--mod tanit` felülírja a `source/void_swarm_ppo_xp.zip` modellt és a `source/tanitas_naplo_xp.json` naplót. Ha meg akarod tartani a meglévő modellt, adj meg egyedi fájlnevet a `--modell` kapcsolóval!

