# Podněty z Boy-UseCases (a z uzavření projektu Voxelizer / Boy 2026-12-24)

## 2026-12-24 · boy-usecases · I / H1 · chybějící kontrola
- Co se stalo: `project.json` má `distribution: "private"` a README tvrdilo „soukromé repo“, na GitHubu bylo veřejné. Audit to nepozná.
- Návrh: když je dostupné `gh`, porovnat `distribution` s `gh api repos/<repo> --jq .private` a neshodu hlásit; bez sítě stav „neověřeno“.
  Stejně hlásit data s licencí „nešířit / research only“ ve veřejném repu.
- Stav: otevřený

## 2026-12-24 · boy-usecases · G2 · falešný poplach
- Co audit řekl: „skript: ne; README: ne“.
- Co je v kódu: pakl vyrábí `tools/generuj.py`, příkaz je v README i v `project.json` → `std.build`. Kontrola (`scripts/chk_app.py`, G2)
  zná jen `build.*`, `Makefile`, `tools/build.*` a `package.json`; ze `std.build` čte jen hodnotu `none`.
- Návrh: uznat `std.build`, pokud soubor z příkazu v repu existuje, a v README hledat i ten příkaz.
- Stav: otevřený

## 2026-12-24 · všechny · SKILL.md · rozpor
- Co se stalo: uložený skill `sw-standardy` a `SKILL.md` v repu mají stejnou verzi 1.3.0, ale liší se. V uloženém je pravidlo „deník spojit,
  ne přepsat“, volba `--ref` u chyb a další pasti; v repu zůstalo „přepsat“. Pravidlo „při jiné verzi platí repo“ rozdíl nezachytí a sešna,
  která se řídí repem, může smazat cizí záznamy deníku.
- Návrh: přenést text uloženého skillu do repa, zvednout verzi (1.3.1) a do samotestu přidat kontrolu, že SKILL.md obsahuje spojení deníku.
- Stav: otevřený, priorita vysoká

## 2026-12-24 · všechny · denik/lessons.md · nápad
- Co se stalo: deklarovaná mez je 40 řádků, soubor jich má přes 130. Sešna ho čte celý na začátku, většina lekcí se jí netýká.
- Návrh: rozdělit podle rozsahu (`lessons/web3d.md`, `lessons/desktop.md`, `lessons/ocr.md`, `lessons/vsude.md`), v rozcestníku nechat jen „všude“.
- Stav: otevřený

## 2026-12-24 · voxelizer · F2 · nápad
- Co se stalo: `t10_vykon` měří p99 času procesoru proti pevné mezi 8 ms; ve stejném kontejneru vyšlo 10 / 7 / 8 / 8,2 ms, tedy 2 ze 4 běhů padly.
- Návrh: do `references/skalovani.md` doporučit u časových testů opakování (nejlepší ze 3) nebo poměr ke kalibrační smyčce stroje; tvrdou mez nechat na počty.
- Stav: otevřený

## 2026-12-26: zamyšlení nad deníky řady Boy (PicsViewer, PDF-boy, OCR-boy, Paint-Boy)

Podklad: 146 chyb zapsaných od 24. 12. (PDF-boy 74, OCR-boy 31, PicsViewer 26, Paint-Boy 14, pakl 1). Příčiny jsem třídila čtením, ne měřením.

Co se opakuje napříč programy:

1. **Knihovna nebo Windows tiše udělá něco jiného, než slibuje** (PyMuPDF, Qt, Pillow, Koš, Tesseract). Zkouška musí číst výsledek jiným nástrojem.
2. **Program hlásí hotovo, i když se to nepovedlo celé.** Patří sem i CI, která skončí zeleně se spadlými zkouškami.
3. **Tentýž stav na dvou místech** (počítadlo vedle dat, historie ve dvou oknech, zástupce souseda místo souseda).
4. **Zkouška ověří, že věc existuje, ne že je vidět a správně.** Proto chyby nacházely snímky oken, náhodná práce, celé úkoly a nezávislá sešna.

Návrhy na 1.5:

- **Brána lidské zkoušky.** Od 24. 12. vyšlo 53 verzí (PDF-boy 27, PicsViewer 11, OCR-boy 9, Paint-Boy 6) a žádnou nezkusil člověk na cílovém
  počítači. Návrh: `project.json` drží poslední verzi, kterou člověk zkusil; po N dalších vydáních kontrola povolí už jen opravy.
- **Zkouška v cestě s češtinou** pro typ `desktop`: hotový program ve složce s háčky udělá hlavní práci.
- **Zmrazená sada k předání**: `std` umí zapsat verze, otisky a kroky pro člověka.
- `denik/lessons.md` má už přes 180 řádků, podnět z 24. 12. o rozdělení podle rozsahu proto zvyšuji na vysokou prioritu.
