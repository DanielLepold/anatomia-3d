# 3D anatómia

> **In English:** This is a Hungarian-language study aid for human anatomy: an interactive 3D model of the bones, joints, muscles, nerves and internal organs. It runs in the browser from a single HTML file, with no installation and no internet connection needed. The interface and the descriptions are in Hungarian.

Forgatható, magyar nyelvű 3D anatómia sporttudományi tanulmányokhoz. A csontok, ízületek, izmok, idegek és belső szervek a tananyag szerint vannak csoportosítva, és mindegyik ki-be kapcsolható.

**[⬇ Letöltés: anatomia-3d.html](https://github.com/DanielLepold/anatomia-3d/releases/latest/download/anatomia-3d.html)** (28 MB)

![A deltaizom és a csontok, amelyekhez kapcsolódik](docs/kep.jpg)

## Használat

1. Töltsd le az `anatomia-3d.html` fájlt a fenti linkről.
2. Nyisd meg dupla kattintással.

Ennyi: a böngészőben fut, nem kell hozzá telepítés, szerver vagy internet. Számítógépen, Chrome-ban vagy Edge-ben ajánlott.

| Művelet | Egér | Billentyű |
|---|---|---|
| Forgatás | bal gomb húzása | |
| Eltolás | jobb gomb, vagy Shift és húzás | |
| Nagyítás | görgő | |
| Kijelölés | kattintás | |
| Kijelölt elrejtése | | H |
| Csak a kijelölt látszik | | I |
| Kapcsolódások | | K |
| Csont részei | | R |
| Átlátszó környezet | | X |
| Ráközelítés | | F |
| Visszavonás | | Z |
| Kijelölés törlése | | Esc |

## Szűrés: mi látszódjon?

- **Gyors nézetek**: csontok és izmok, csak csontok, csontok és ízületek, csak izmok, csontok és idegek, csontok és szervek, csak szervek.
- **Lista a bal oldalon**: egész rendszer, csoport vagy egyetlen elem is kikapcsolható.
- **Izomréteg**: a felületes izmok lehámozhatók, így látszanak a mélyebbek.
- **Csak a kötelező izmok**: a tananyagban kötelezőnek jelölt izmok.
- **Testfél**: mindkettő, csak a jobb vagy csak a bal.
- **Színezés csoport szerint**.
- **Keresés** magyar és latin névre.

## Részletek: mit tudhatsz meg egy elemről?

- **Minek a része?** Például: Izmok › A felső végtag izmai › Vállizmok › Rotátorköpeny.
- **Leírás**: izomnál eredés, tapadás és működés; csontnál hová tartozik, mivel ízesül, és melyek a fontos részei; szervnél a feladata.
- **Kapcsolódások**: a kijelölt izom és a csontjai. Piros csontról ered, kék csontra tapad, a lila mindkettő. Csontnál a róla eredő és a rá tapadó izmok.
- **Részei a csonton**: a csont megnevezett részei (tövis, vállcsúcs, gumó, könyökdudor…) kivezetett feliratokkal. Egy részre kattintva a csont odafordul.
- **Mivel ízesül? › Mutasd**: a csont és a szomszédai külön színnel, felirattal az érintkezés helyén. Egy csontra kattintva odaközelít.
- **Átlátszó környezet**: a mélyen fekvő izmok és szervek is láthatók a helyükön.

![A lapocka részei](docs/reszek.jpg)

## Milyen jegyzet alapján készült?

- **Anatómia**: a Magyar Testnevelési és Sporttudományi Egyetem hét anatómia előadása alapján: csonttan, ízülettan, általános izomtan, törzsizmok, felső végtag, alsó végtag, izomtani összefoglalás. Innen való a csoportosítás és a kötelező izmok jelölése. Az „Előadás/dia: 5/15” jelentése: 5. előadás, 15. dia.
- **Élettan**: az „Élettan” címkés szervek leírása Osváth Péter *Sportélettan, sportegészségtan* című tankönyvének tartalmát foglalja össze saját szavakkal, oldalszámmal.
- **Kiegészítés**: a „Kiegészítés” sorok, a „nincs a tananyagban” címkés elemek, valamint az izmok és csontok kapcsolatlistájának egy része általános anatómiai ismeret.

Hallgatói segédlet, nem hivatalos egyetemi tananyag. Az előadások és a tankönyv képei nincsenek benne.

## Milyen repókra épül?

| Forrás | Mit vettünk át? | Licenc |
|---|---|---|
| [Z-Anatomy](https://www.z-anatomy.com/) | a 3D atlasz, a modell alapja | CC BY-SA 4.0 |
| [BodyParts3D](https://lifesciencedb.jp/bp3d/) (© DBCLS) | a Z-Anatomy eredeti alakzatai | CC BY-SA 2.1 JP |
| [DrMuratAltun/anatomi-simulatoru](https://github.com/DrMuratAltun/anatomi-simulatoru) | a Z-Anatomy webre egyszerűsített modellfájljai | CC BY-SA 4.0 |
| [Grypa-JJ/anatomy-atlas-3d](https://github.com/Grypa-JJ/anatomy-atlas-3d) | a csontrészek címkepontjai | CC BY-SA 4.0 |
| [Kevin-Mattheus-Moerman/BodyParts3D](https://github.com/Kevin-Mattheus-Moerman/BodyParts3D) | a két vese | CC BY-SA 2.1 JP |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | 3D megjelenítés a böngészőben | MIT |

A változtatások részletesen: [FORRASOK.md](FORRASOK.md).

## Mennyire pontos?

- A modell a Z-Anatomy atlasz egyszerűsített változata, férfi testet ábrázol.
- A „Kapcsolódások” az **egész csontot** színezi, nem a pontos tapadási helyet. Azt a leírás adja meg.
- A csontrészek jelölői a csont felszínére igazított címkepontok; néhányat a csont alakja alapján pontosítottunk.
- A „Mutasd” az érintkezés helyét jelöli, nem a teljes ízfelszínt.
- Az izmok halvány, inas végeit a program az izom alakjából becsüli, ez csak szemléltetés.
- Az agy hiányzik, mert a forrásmodell licence nem egyértelmű. A húgyvezeték nem illeszkedik tökéletesen a veséhez, mert a kettő más modellből való.
- Tanulási segédlet, orvosi célra nem használható.

Hibát találtál? Jelezd az [Issues](https://github.com/DanielLepold/anatomia-3d/issues) oldalon.

## Fejlesztőknek

Futtatás a forrásból: `python3 -m http.server 8123 --bind 127.0.0.1`, majd <http://localhost:8123>. Macen elég az `inditas.command` fájlra duplán kattintani.

| Fájl | Mi ez? |
|---|---|
| `epit.py` | a csoportosítás, a magyar nevek és a szervek leírása; ebből lesz az `adat.json` |
| `leirasok.json` | eredés, tapadás, működés, csont- és ízülettábla |
| `pontok.json` | a csontrészek helye; az `eszkozok/pontok.py` készíti |
| `app.js`, `index.html`, `stilus.css` | a felület |
| `modell/` | a 3D modellfájlok |
| `eszkozok/egyfajl.py` | elkészíti a letölthető `dist/anatomia-3d.html` fájlt |
| `eszkozok/karcsusit.py` | kiveszi a modellből a nem használt darabokat |
| `eszkozok/vese.py` | a vesék átvétele a BodyParts3D-ből |

Módosítás után: `python3 epit.py && python3 eszkozok/egyfajl.py`. Csak Python kell hozzá, más csomag nem.

## Licenc

A programkód MIT ([LICENSE](LICENSE)). A 3D modell és a csontrészek pontjai CC BY-SA 4.0: továbbadáskor meg kell nevezni a forrásokat, és ugyanezt a licencet kell használni.
