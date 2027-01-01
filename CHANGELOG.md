# Kiadási napló

## 2.1.2 (2027-01-01)

Igazodás a Home Assistant Marketplace előírásaihoz. Az érzékelők és a kártyák működése nem változik.

### Változások

- A manifest megadja, hogyan éri el az integráció az adatokat (`connectivity`), így a Marketplace szűrőjében is megtalálható.
- A kártyák szerkesztőjéből a súgó ikonnal megnyitható a leírásuk.
- A tesztek a Home Assistant hivatalos tesztcsomagjára álltak át, és minden módosításkor maguktól lefutnak.

### Dokumentáció

- A README-ben gomb nyitja meg a telepítést és a beállítást. A Marketplace-ben a telepítési rész nem jelenik meg.

## 2.1.1 (2026-12-29)

### Javítások

- Az integráció törlése után a kártyák szkriptje azonnal eltűnik, nem csak a következő újraindításkor.
- Frissítés után a böngésző biztosabban az új kártyafájlokat tölti be.
- A naplóban az is megjelenik, amikor a vizmuvek.hu egy kiesés után újra elérhető.
- Súgószöveg került a nyelvválasztóhoz és a területek módosításához.

### Dokumentáció

- A leírásba bekerült a Marketplace-ből való telepítés. A Home Assistant 2026.11 óta ez váltja fel a HACS-t.

### Frissítés

Frissítés után indítsd újra a Home Assistantot, majd töltsd újra az oldalt.

## 2.1.0 (2026-12-28)

### Változások

- A kártyákon már nem lehet másik kerületet vagy települést választani, csak a kiválasztott terület neve látszik. A területet a kártya szerkesztőjében adhatod meg.
- Megszűnt a **Területválasztó a kártyán** (`area_picker`) és az **Összehangolás a többi kártyával** (`sync`) beállítás.
- Az integráció kategóriát kapott (helyi szolgáltatások), hogy könnyebb legyen megtalálni.

### Frissítés

- A meglévő kártyák a szerkesztőjükben megadott területet mutatják. Ha ott nem választottál, az integrációban elsőként kiválasztottat.
- A megszűnt beállításokat nem kell törölni a YAML-ból, a kártyák figyelmen kívül hagyják őket.
- Frissítés után indítsd újra a Home Assistantot, majd töltsd újra az oldalt.

## 2.0.0 (2026-12-27)

### Változások

- Megszűnt a **Vízminőségi térkép** és az **Összehasonlítás** kártya.
- Megmaradt az Áttekintés, a Vízkeménység, a Paraméterek és a Mini kártya. Ezek működése és beállításai nem változnak.

### Frissítés

- Ha a műszerfaladon van térkép vagy összehasonlítás kártya, töröld, mert a frissítés után hibaüzenet jelenik meg a helyén.
- Frissítés után indítsd újra a Home Assistantot, majd töltsd újra az oldalt.
- Az érzékelők és a kiválasztott területek nem változnak.

## 1.1.0 (2026-12-26)

Választható a magyar és az angol nyelv.

### Újdonságok

- A nyelv az integráció beállításaiban választható. Alapból magyar, akkor is, ha a Home Assistant angolra van állítva.
- A választott nyelv érvényes a kártyákra, a kártyák szerkesztőjére, az érzékelők nevére és a beállító ablakokra is.
- A kártyákon külön is megadható a nyelv, így egy műszerfalon magyar és angol kártya is lehet.
- Az integráció hozzáadása után üzenet jelzi, hogy frissíteni kell az oldalt, és hol találhatók a kártyák.

### Frissítés

- Frissítés után indítsd újra a Home Assistantot, majd töltsd újra az oldalt.
- Ha eddig angolul jelentek meg az érzékelők, magyarra váltanak. Az angolt az integráció fogaskerék ikonjával állíthatod vissza.
- Az érzékelők azonosítói nem változnak, az automatizálásaidat nem kell módosítani.

## 1.0.0 (2026-12-26)

Az első nyilvános kiadás.

### Újdonságok

- **Integráció** a Fővárosi Vízművek vízminőségi adataihoz. A beállításkor mind a 23 budapesti kerület és a 11 ellátott település kereshető listából választható, egyszerre több is.
- **Érzékelők** minden kiválasztott területhez: a tíz közölt paraméter, a keménység német fokban és a vízkeménység besorolása.
- **Hat magyar nyelvű kártya**, grafikus szerkesztővel:
  - Áttekintés: vízcsepp a keménységgel és csempék a fő paraméterekhez
  - Vízkeménység: félköríves műszer vagy vízszintes sáv, átváltással
  - Paraméterek: részletes lista határértékekkel és magyarázattal
  - Összehasonlítás: a területek rangsora egy paraméter szerint
  - Térkép: Budapest és környéke sematikus, színezett térképen
  - Mini: egysoros összefoglaló
- A kártyákon bármelyik terület megjeleníthető, az is, amelyikhez nincs érzékelő. Több kártya területválasztása összehangolható.
- Ötféle stílus (Home Assistant téma, Mélyvíz, Pasztell, Üveg, Átlátszó), választható kiemelőszín és négy keménységi mértékegység.
- Ha a vizmuvek.hu nem érhető el, az utolsó ismert adatok maradnak, és ezt a kártya jelzi.
- Saját ikon: vízcsepp, benne a Lánchíd sziluettjével. Home Assistant 2026.3-tól jelenik meg.

### Tudnivalók

- Az értékek időszaki átlagok, nem valós idejű mérések.
- Home Assistant 2026.2 vagy újabb kell hozzá.
