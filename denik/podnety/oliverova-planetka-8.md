# Podněty – Oliverova Planetka 8 (oliverova-planetka-8)

## 2026-12-24 · oliverova-planetka-8 · G1 · falešně splněno
- Co audit řekl: G1 ● „npm test: ano, souborů testů: 75“.
- Co je v kódu: `package.json` → `"test": "node test/smoke.mjs"`, soubor `test/smoke.mjs` neexistuje (`ls test/smoke.mjs` → chyba). `npm test` tedy padá hned.
- Návrh: G1 ověří, že soubor, který skript `test` volá (`node X`, `bash X`, `npx playwright test X`), existuje; jinak ◐ s nálezem „skript odkazuje na chybějící soubor“.
- Stav: otevřený

## 2026-12-24 · oliverova-planetka-8 · A2, A4, B1, B2, C1, E2 · nápad
- Co audit řekl: archiv staré linie `ref/v6/` (3,9 MB, `SPUSTIT_planetka_v6.html` 28 613 ř., `archive/v4_parts/`) se počítá jako kód a shodí A2 (copies=16), B1 (max 28 613 ř.), B2 (722 ř.), C1, E2; naopak „plní“ D3 a D4, které hra sama nemá.
- Zkouška: strom bez `ref/` → křivka 46 / 54 / 68 % místo 39 / 44 / 61 %.
- Návrh: v `project.json` `std.archive_dirs` (nebo `ignore_dirs`) se stejným účinkem jako `external/` ve `VENDOR_PARTS`; do reportu řádek „vynecháno jako archiv: ref/ (N souborů)“. Lekce `[repa s archivem předchozí verze]` v `denik/lessons.md` dnes radí přesun do `external/` – konfigurace by ušetřila přesun a rozbité odkazy v dokumentech.
- Stav: otevřený
