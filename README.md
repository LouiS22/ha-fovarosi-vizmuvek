<img src="docs/ikon.svg" width="96" align="right" alt="Vízcsepp, benne a Lánchíd sziluettje">

# Fővárosi Vízművek vízminőség – Home Assistant

Milyen kemény a víz nálad, mennyi benne a nitrát vagy az ólom, és hogyan viszonyul mindez a határértékekhez? Ez az integráció a Fővárosi Vízművek közzétett vízminőségi adatait hozza be a Home Assistantba, négy testreszabható kártyával, magyarul vagy angolul. API-kulcs nem kell.

![Az áttekintés, a paraméterek, a keménység és a mini kártya](docs/kartyak.webp)

## Mit kapsz

- **34 terület listából:** mind a 23 budapesti kerület, valamint Biatorbágy, Budakeszi, Budaörs, Dunabogdány, Halásztelek, Kisoroszi, Pócsmegyer, Százhalombatta, Szigetmonostor, Szigetszentmiklós és Tököl.
- **10 paraméter:** összes keménység, nitrát, nitrit, ammónium, szabad aktív klór, ólom, arzén, kalcium, magnézium, vezetőképesség. Ahol az adatközlés megad határértéket, az is látszik.
- **Négy kártya** grafikus szerkesztővel, ötféle stílussal és szabadon választható színnel. Követik a világos és a sötét témát.
- **Érzékelők** a kiválasztott területekhez, előzményekkel. Automatizálásban is használhatók.

<!-- ha-marketplace:exclude-start -->
## Telepítés

Home Assistant 2026.2 vagy újabb kell hozzá.

### Marketplace-ből (Home Assistant 2026.11-től)

[![Megnyitás a Home Assistantban](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=LouiS22&repository=ha-fovarosi-vizmuvek&category=integration)

Vagy kézzel:

1. **Beállítások > Marketplace > Hozzáadás hivatkozásból**: a **GitHub-hivatkozás** mezőbe illeszd be ezt a címet: `https://github.com/LouiS22/ha-fovarosi-vizmuvek`. Ha még nem kapcsoltad össze a GitHub-fiókoddal, előbb ezt kéri.
2. Nyisd meg a listában a **Fővárosi Vízművek vízminőség** bejegyzést, és válaszd a **Telepítés** gombot.
3. Ha a Home Assistant újraindítást kér, indítsd újra.

### HACS-szal (Home Assistant 2026.10-ig)

1. HACS > ⋮ > **Egyéni tárolók**: add hozzá ezt a címet: `https://github.com/LouiS22/ha-fovarosi-vizmuvek`, típusa **Integráció**.
2. Keresd meg a **Fővárosi Vízművek vízminőség** bejegyzést, és töltsd le.
3. Indítsd újra a Home Assistantot.

### Kézzel

Másold a `custom_components/fovarosi_vizmuvek` mappát a konfigurációs mappád `custom_components` könyvtárába, majd indítsd újra a Home Assistantot.
<!-- ha-marketplace:exclude-end -->

## Beállítás

[![Integráció hozzáadása](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=fovarosi_vizmuvek)

1. **Beállítások > Eszközök és szolgáltatások > Integráció hozzáadása > Fővárosi Vízművek vízminőség**. Válaszd ki a nyelvet, majd a területeket.
2. **Frissítsd az oldalt**: számítógépen Ctrl+F5, telefonon zárd be teljesen, majd nyisd meg újra az alkalmazást.
3. A műszerfalon: **Kártya hozzáadása > Kártya szerint**, és keress a „vízminőség” szóra.

A kártyákat az integráció magától betölti, erőforrást nem kell felvenni. A nyelv és a területek később az integráció fogaskerék ikonjával módosíthatók.

### Nyelv

A kártyák, az érzékelők és a beállító ablakok alapból magyarul jelennek meg, akkor is, ha a Home Assistant angol nyelvű. Az angolt az integráció fogaskerék ikonjával választhatod. A kártyákon a **Nyelv / Language** mezővel ettől eltérő nyelv is megadható.

## Kártyák

| Kártya | Típus |
|---|---|
| Áttekintés: vízcsepp és paramétercsempék | `custom:vizmuvek-attekintes-card` |
| Vízkeménység: műszer vagy sáv, átváltással | `custom:vizmuvek-kemenyseg-card` |
| Paraméterek: lista határértékkel, magyarázattal | `custom:vizmuvek-parameterek-card` |
| Mini: egysoros összefoglaló | `custom:vizmuvek-mini-card` |

Minden beállítás elérhető a grafikus szerkesztőben:

![A kártya grafikus szerkesztője](docs/szerkeszto.webp)

A kerületet vagy települést a szerkesztőben adhatod meg, a kártyán csak a neve látszik. Több területhez vegyél fel több kártyát.

YAML-ban a `type` kivételével minden elhagyható.

### Közös beállítások

| Kulcs | Érték | Alapértelmezés |
|---|---|---|
| `area` | `auto` vagy területazonosító, pl. `budapest_xi_kerulet`, `tokol` | `auto` |
| `language` | `hu` vagy `en`; elhagyva az integrációban választott nyelv | – |
| `style` | `tema`, `melyviz`, `pasztell`, `uveg`, `atlatszo` | `tema` |
| `accent` | kiemelőszín, `[piros, zöld, kék]` | `[37, 125, 224]` |
| `hardness_unit` | `nk`, `cao`, `fh`, `mmol` | `nk` |
| `title`, `show_title`, `compact`, `show_footer` | cím, tömör nézet, időszak és forrás | – |

### Kártyánként

| Kártya | Kulcsok |
|---|---|
| áttekintés | `parameters`, `columns` (1–5), `show_hero`, `show_status`, `show_meter`, `show_icons`, `animate` |
| keménység | `layout` (`iv` vagy `sav`), `show_conversions`, `show_tip` |
| paraméterek | `parameters`, `show_meter`, `show_limits`, `show_icons` |
| mini | `parameters` |

Paraméterek: `kemenyseg`, `nitrat`, `nitrit`, `ammonium`, `klor`, `olom`, `arzen`, `kalcium`, `magnezium`, `vezetokepesseg`.

```yaml
type: custom:vizmuvek-attekintes-card
area: budapest_xi_kerulet
style: melyviz
columns: 2
parameters: [nitrat, olom, arzen, klor]
```

## Érzékelők

Minden kiválasztott terület egy eszköz, 12 érzékelővel: a tíz közölt paraméter, a keménység német fokban és a vízkeménység besorolása. A kártyák a ki nem választott területeket is meg tudják jeleníteni, de előzményük csak az érzékelőkkel rendelkező területeknek van.

## Amit az adatokról tudni kell

- **Nem valós idejű mérések.** Az értékek a fogyasztói csapokon mért, több hónapos átlagok; a pontos időszak a kártyák alján látszik. Az integráció naponta egyszer kérdezi le az oldalt.
- **Nem a te csapodon mérték őket.** A lakóépület belső hálózata módosíthatja a víz minőségét, régi ólomcsöveknél például az ólomtartalmat.
- **Pótolt értékek.** A szolgáltató részletes adatközlése szerint ahol egy területen kevés a minta, a budapesti átlagot adják meg. A weboldal nem jelöli, melyek ezek.
- **„<” jel:** a kimutatási határ alatti érték. Az érzékelő állapota ilyenkor maga a kimutatási határ, a `kimutatasi_hatar_alatt` attribútum pedig `true`.
- **Határértékek:** a szolgáltató adatközlésében feltüntetett, az 5/2023. (I. 12.) Korm. rendelet szerinti értékek, a `const.py` fájlban rögzítve. Jogszabályváltozáskor ott kell frissíteni őket.
- **Keménységi osztályok:** a Fővárosi Vízművek besorolása. A két osztály határára eső érték (például 180 mg/l CaO) itt a keményebb osztályba kerül.

## Hibaelhárítás

- **„Custom element doesn't exist”:** töltsd újra az oldalt Ctrl+F5-tel, illetve ürítsd a mobilapp gyorsítótárát.
- **A vizmuvek.hu nem érhető el:** az utolsó ismert adatok maradnak, a kártya alján figyelmeztetés jelenik meg, és az integráció óránként újra próbálkozik.
- **Az integrációnak nincs ikonja:** a saját ikonok megjelenítéséhez Home Assistant 2026.3 vagy újabb kell.
- **Nincs vízminőségi táblázat:** valószínűleg átalakult a weboldal; a feldolgozás a `parser.py` fájlban van.

## Változások

A változatok leírása a [kiadási naplóban](CHANGELOG.md) olvasható.

## Eltávolítás

Töröld az integrációt az Eszközök és szolgáltatások oldalon, majd a Marketplace-ben vagy a HACS-ban a letöltést (kézi telepítésnél a `custom_components/fovarosi_vizmuvek` mappát), és indítsd újra a Home Assistantot.

## Tesztek

Python 3.14 kell hozzájuk.

```
pip install pytest-homeassistant home-assistant-frontend
python -m pytest
```

---

Nem hivatalos projekt, nem áll kapcsolatban a Fővárosi Vízművekkel. Licenc: [MIT](LICENSE).

---

**English:** water quality data for the 23 districts of Budapest and 11 nearby towns, published by Budapest Waterworks, with four dashboard cards. In **Settings > Marketplace > Add from link**, enter `https://github.com/LouiS22/ha-fovarosi-vizmuvek` and install it (on Home Assistant 2026.10 or older, add it to HACS as a custom repository, type: Integration, and restart). Then add the **Fővárosi Vízművek vízminőség** integration and choose **English** in the first step. Reload the page, then add the cards from the **By card** tab. Unofficial project.
