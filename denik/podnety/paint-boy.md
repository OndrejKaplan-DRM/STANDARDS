# Podněty z projektu Paint-Boy (C# WinForms, .NET Framework 4.8)

## 2026-12-09 – první proutek na projektu v C#

1. **Katalog nezná C#.** `scan.py` `CODE_EXT` nemá `.cs`, takže `std map` vypsal 1 soubor z 27 a velikostní a kódové kontroly (A3, B*) .cs nevidí.
   G1 hledá testy jen v `.js/.mjs/.cjs/.py/.ts` a `npm test`; projekt má `tests/Tests.cs` a jeden příkaz `python build.py --test`.
   Návrh: `.cs` do `CODE_EXT`; G1 přijme `project.json` → `std.test` (příkaz) nebo testy `*.cs` ve složce `tests/`; `std map` čte první komentář `//`.
   V projektu zatím výjimka G1 do 2027-03-31 a vlastní mapa `python build.py --map`.
2. **Globální lekce se v novém repu neuplatnila sama.** Lekce PDF-boy o cp1252 (výpis češtiny v CI na Windows) byla v `denik/lessons.md`,
   a přesto první běh CI Paint-Boy spadl na `UnicodeEncodeError` ve vlastním `build.py`. Návrh: `std init` (nebo SKILL.md §4 Nový projekt)
   vypíše 3–5 lekcí „pro každý nový projekt“ (u desktopových: UTF-8 výstup a `PYTHONUTF8=1` v CI, snímky skutečného okna, výsledky do `ci-results`).
3. **Typ desktop.** Typ `tool` sedí jen napůl: Paint-Boy je okenní aplikace (klávesy E2 a panel E1 by dávaly smysl, WebGL a smyčka ne).
   Návrh: typ `desktop` = `app` bez WebGL/F5/D4 a s kontrolou rozpočtu startu z `project.json` → `budgets.start_ms`.
4. **`denik/lessons.md` má víc než 40 řádků** (44 před tímto zápisem). Hlavní sešna STANDARDS by je měla zhustit.

## 2026-12-09 – 0.2.0
- G1 dál výjimkou (testy v C#); katalog by mohl uznat `tests/*.cs` s vlastním spouštěčem nebo `python build.py --test` z `project.json` (`std.test_cmd`).
- Nápad na kontrolu: projekt s `CompositingQuality.HighQuality` a testy přesných barev v CI jen na Linuxu → varování (gama ve Windows GDI+).

## 2026-12-11 – 0.9.0 (celková kontrola a podrobné zkoušky)
1. **I5 nevidí kontrolní součty, které vznikají při sestavení.** `chk_app.py` → `I5` hledá `sha256sums|.sha256|BUILD.json` jen mezi soubory repa.
   Paint-Boy `dist/SHA256SUMS` vyrábí `build.py`, CI ho kopíruje do `ci-results` a SHA-256 zipu píše do popisu vydání; `dist/` se neverzuje (A1).
   Audit pro S2 proto hlásí `dist_integrity=0`, i když se součet s vydáním zveřejňuje. Návrh: uznat `project.json` → `std.dist_integrity: "kde"`,
   nebo hledat zápis SHA-256 v sestavovacím skriptu a ve workflow.
2. **`std log` zkrátí text na 200 znaků bez upozornění** (`journal.py`, `what[:200]`): věta v deníku skončila v půlce slova a přišlo se na to až
   při psaní předávky. Návrh: vypsat varování („zkráceno, zbytek patří do --why“), nebo delší text odmítnout.
3. **Tři vzory zkoušek pro typ desktop** (až bude): a) každý nástroj × varianta s porovnáním pixelů po Zpět, b) jeden šev pro modální okna,
   c) dlouhý běh s počítáním objektů systému i vlastních seznamů. V této sešně našly 5 z 11 chyb; lekce jsou v `denik/lessons.md`.
   D2 je v projektu atestované z téže zkoušky (`cycle_growth_pct` 0,7).
4. **`denik/lessons.md` má 76 řádků** (mez 40; podnět z 2026-12-09 trvá).
