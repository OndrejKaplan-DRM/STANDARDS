# Práce uživatele se neztratí (standard D6)

Zadání Ondřeje 2026-12-24: „Nesmí si nic omylem přepsat nebo smazat.“ Revize PicsVieweru, PDF-boye, OCR-boye a Paint-Boye
téže noci našla osm způsobů, jak program o práci připraví, a k nim 27 zkoušek; na tehdejších verzích jich neprošlo 25.
Programy přitom vlastní zkoušky měly, jen se na tyhle případy neptaly.

## Jak standard splnit

V `project.json` ke každému scénáři zkoušku, která ho hlídá, nebo důvod, proč se programu netýká:

```json
"std": { "type": "desktop", "data_safety": {
  "vicestrankovy": "tests/test_ulozeni.py::test_tiff_si_necha_vsechny_strany",
  "stejny_soubor": "netýká se: program soubory nepřesouvá ani nepřejmenovává"
} }
```

Audit ověří, že soubor existuje a zkouška toho jména v něm je. Jestli zkouška zkouší to pravé, posuzuje kontrolor (SKILL.md §3).
Zkouška musí nejdřív na staré verzi padat; bez toho se neví, že něco hlídá.

## Osm scénářů

| Klíč | Co se stalo | Zkouška | Oprava |
|---|---|---|---|
| `vicestrankovy` | Program ukazuje jednu stranu TIFFu nebo snímek GIFu, uloží jen ji a zbytek zmizí. | Soubor o 3 stranách projet každou úpravou a uložením, spočítat strany. | Před zápisem zjistit počet stran; upravit všechny, nebo uložit jako nový soubor a říct to. |
| `existujici_cil` | Přejmenování podle šablony, dávka nebo přípona doplněná až po dialogu přepíše jiný soubor. | Cíl předem existuje s jiným obsahem; po operaci je beze změny, nebo přišel dotaz. | Existenci ověřit až na **konečném** jménu; zakládat výlučně (`open(…, 'x')`, `FileMode.CreateNew`); dvě položky dávky nesmějí mířit na totéž jméno. |
| `zmena_zvenci` | Soubor mezitím uložil jiný program a Ctrl+S jeho práci přepíše. | Po otevření soubor změnit zvenku, uložit. | Při otevření si pamatovat velikost a čas (nebo SHA-256), před zápisem porovnat a při rozdílu se zeptat. |
| `selhani_zapisu` | Plný disk nebo zamčený cíl: originál useknutý a dočasný soubor smazaný. | Podstrčit chybu při výměně souboru, nebo malý plný svazek; originál jde otevřít a práce je dostupná. | Zapsat vedle, **zkontrolovat, teprve pak** vyměnit (`os.replace`, `File.Replace`). Když výměna selže, dočasný soubor nechat a říct, kde je. |
| `pad_programu` | Po pádu nebo výpadku proudu je rozdělaná práce pryč. | Proces ukončit natvrdo po úpravě, spustit znovu. | Průběžná záloha rozdělané práce do složky programu; nová se zapíše dřív, než se smaže stará. |
| `neulozena_prace` | Otevření jiného souboru, nové zpracování nebo zavření zahodí úpravy bez dotazu. | U každé cesty ven z rozdělané práce čekat dotaz. | Jedna funkce „smím to zahodit?“, kterou volají všechny cesty; hromadné zpracování nesmí spadnout kvůli jedné straně. |
| `stejny_soubor` | Přesun „jinam“, kde cíl je tentýž soubor (jiná velikost písmen, síťová cesta), soubor smaže. | Přesun na tutéž složku zapsanou jinak; soubor musí zůstat. | `os.path.samefile` před přesunem a před smazáním zdroje. |
| `udaje_souboru` | Po uložení chybí EXIF, barevný profil, přílohy, záložky, odkazy, vrstvy nebo popisky, které program neukazuje. | Vzorek s těmito údaji uložit a porovnat jejich seznam. | Upravovat původní dokument na místě, neskládat ho znovu ze stran; co nejde zachovat, předem říct. |

## Pravidla, která z toho plynou

- **Kontrola výsledku patří před výměnu originálu.** Po ní už jen oznamuje škodu.
- **Hláška smí tvrdit jen to, co program ověřil.** „Uloženo“ po `cv2.imwrite` bez přečtení návratové hodnoty nic neznamená
  (při chybě vrátí `False` a mlčí).
- **Koš není záruka.** Na síťovém disku nebo flashce Windows smaže natrvalo; `SHFileOperation` potřebuje příznak
  `FOF_WANTNUKEWARNING` (0x4000), aby se zeptal.
- **Zpět musí umět vrátit i přepsaný soubor**, ne jen obraz na plátně: před zápisem kopii do zálohy.
- Zkouška se spouští na kopii souborů v dočasné složce, nikdy na skutečných dokumentech.
