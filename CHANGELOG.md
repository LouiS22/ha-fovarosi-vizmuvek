# Kiadási napló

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
