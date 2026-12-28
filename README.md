# 3D anatómia

Forgatható, magyar nyelvű 3D anatómia sporttudományi tanulmányokhoz. Csontok, ízületek, izmok és a legfontosabb idegek a tananyag szerint csoportosítva, a belső szervekkel együtt.

![A deltaizom és a csontok, amelyekhez kapcsolódik](docs/kep.jpg)

## Mire jó?

- **Kikapcsolható minden**, amit nem akarsz látni: egész rendszer, csoport vagy egyetlen izom.
- **Kattintásra megmutatja, minek a része**, például: Izmok › A felső végtag izmai › Vállizmok › Rotátorköpeny. Mellette ott az eredés, a tapadás és a működés.
- **Kapcsolódások**: csak a kijelölt izom és a csontjai látszanak. Piros csontról ered, kék csontra tapad, a lila mindkettő. Csontnál a róla eredő és a rá tapadó izmokat mutatja.
- **Részei a csonton**: a kijelölt csont megnevezett részei (tövis, vállcsúcs, gumó, könyökdudor…) kivezetett feliratokkal, forgatható módon. Egy részre kattintva a csont odafordul.
- **Belső szervek**: légzés, szív és erek, emésztés, kiválasztás, mirigyek, nyirokszervek. Az élettan tananyagában is szereplő szerveknél ott a tankönyv oldalszáma. A listából választott szerv körül minden más átlátszó lesz.
- **Izomrétegek**: a felületes izmok lehámozhatók.
- Keresés magyar és latin névre, csak a kötelező izmok, csak az egyik testfél, színezés csoport szerint.

![A lapocka részei](docs/reszek.jpg)

## Használat

**1. Egyetlen fájl, telepítés nélkül.** Töltsd le az `anatomia-3d.html` fájlt a Releases oldalról, és nyisd meg dupla kattintással. Windowson és Macen is megy, internet nélkül.

**2. Saját gépen, a forrásból.** A mappában futtasd, majd nyisd meg a <http://localhost:8123> címet:

```bash
python3 -m http.server 8123 --bind 127.0.0.1
```

Macen elég az `inditas.command` fájlra duplán kattintani.

**3. Weboldalként.** A mappa bármilyen statikus tárhelyről működik, GitHub Pagesről is. Onnan a Chrome és az Edge alkalmazásként is telepíti, és az első megnyitás után internet nélkül is elindul.

## Mennyire pontos?

- A modell a Z-Anatomy atlasz egyszerűsített változata. Minden csont, izomfej és szalag külön darab.
- A „Kapcsolódások” az **egész csontot** színezi, nem a pontos tapadási helyet. Azt a leírás adja meg.
- A csontrészek jelölői a Z-Anatomy címkepontjai a csont felszínére igazítva; néhányat a csont alakja alapján pontosítottunk.
- Az izmok halvány, inas végeit a program az izom alakjából becsüli, ez csak szemléltetés.
- A leírások az anatómia előadások alapján készültek; az izmok és csontok kapcsolatlistája részben általános anatómiai kiegészítés.
- Az „Élettan” címkés szervek leírása Osváth Péter *Sportélettan, sportegészségtan* tankönyvének tartalmát foglalja össze saját szavakkal, oldalszámmal. A „Kiegészítés” sorok és a „nincs a tananyagban” címkés szervek általános ismeretek. A modell férfi testet ábrázol. Az agy hiányzik, mert a forrásmodell licence nem egyértelmű. A vese másik, szabadon továbbadható modellből való, ezért a húgyvezeték nem illeszkedik hozzá tökéletesen.
- Tanulási segédlet, orvosi célra nem használható.

## Szerkesztés

| Fájl | Mi ez? |
|---|---|
| `epit.py` | a csoportosítás és a magyar nevek; ebből lesz az `adat.json` |
| `pontok.json` | a csontrészek helye; az `eszkozok/pontok.py` készíti |
| `leirasok.json` | eredés, tapadás, működés, csont- és ízülettábla |
| `app.js`, `index.html`, `stilus.css` | a felület |
| `eszkozok/vese.py` | a vesék átvétele a BodyParts3D-ből |
| `eszkozok/egyfajl.py` | elkészíti a `dist/anatomia-3d.html` fájlt |
| `eszkozok/karcsusit.py` | kiveszi a modellből a nem használt darabokat |

Módosítás után: `python3 epit.py && python3 eszkozok/egyfajl.py`. Csak Python kell hozzá, más csomag nem.

## Licenc

A programkód MIT ([LICENSE](LICENSE)). A 3D modell CC BY-SA 4.0, a forrásokat meg kell nevezni: [FORRASOK.md](FORRASOK.md).
