# Podněty vyřízené ve verzi 1.4.0 (2026-12-25)

Přehled za hlavní sešnu; jednotlivé podněty ve svých souborech zůstávají, jak je projekty napsaly.
„Doložit“ = projekt věc má pod vlastními jmény a ukáže zkoušku: `project.json` → `std.proof: {"F5": "test/t7.cjs::govern"}`.

| Podnět | Odkud | Vyřízení |
|---|---|---|
| Kontroly pro Python a C#, typ `desktop`, rozpočet startu | pdf-boy, picsviewer, paint-boy, domecek | opraveno: `pylang.py`, `cslang.py`, `chk_desktop.py`, F6 |
| Falešný klid: kontrola vidí jen část zdrojáků | domecek | opraveno: „neověřeno“, když přes polovinu kódu nečte |
| Dlouhé řádky (hustota kódu) | povetri, voxelizer | opraveno: B1 `long_lines_pct` 1/10 %; délka funkcí ve znacích ne |
| D3, E3, H2, I5 u desktopu | picsviewer, pdf-boy | opraveno |
| A1 `build/`, vlastní `dist_dirs` | pdf-boy, dinferno, xengine (F4) | opraveno |
| Archiv převzatého kódu | dinosaurus, oliverova-planetka-8 | opraveno: `std.archive_dirs` |
| G1 skript míří na chybějící soubor, testy v C#, `std.test` | oliverova-planetka-8, domecek, paint-boy | opraveno |
| G2 `std.build`, text nápravy | boy-usecases, pdf-boy | opraveno |
| G4 druhý parametr `getContext` | dinosaurus | opraveno |
| G4 vlastní proměnná a podmínka jinde | barrandov | doložit |
| E1 `hlasitost.hudba`, E4 `reset()` | dinosaurus, dinferno | opraveno |
| E2, C1, E4, F5 pod vlastními jmény | arena2, barrandov, dinferno, povetri | doložit; E2 navíc zná `klavesy`, `zkratky` |
| F3 hledá v deníku a dokumentech | xengine, dinosaurus | opraveno |
| I2 „Původ dat“, ukázka v `credits.json` | barrandov, povetri, arena2 | opraveno |
| I5 `BUILD.json` jen ve výstupu | dinosaurus | opraveno |
| Ráčna a výjimky | dinferno, xengine | opraveno: „kryté výjimkou“ zvlášť, návratový kód 0 |
| J1 který řádek je vadný | xengine | opraveno |
| Mlčení deníku při commitech, dávkový zápis | dinferno, pdf-boy | opraveno jako upozornění v `session end`; metrika J1 zatím ne |
| `--at`, `--test`, `choices`, krátký výpis, BrokenPipe, `env` | mortal, soustava200, povetri, domecek, voxelizer, barrandov, pdf-boy, paint-boy | opraveno |
| J2 upozornění hned při zápisu | rekvizitarna, pdf-boy | opraveno |
| Délka `lessons.md`, stáří základny | pdf-boy | opraveno v `session end` |
| `std map` a dokumentační řetězce | barrandov, dinferno | opraveno |
| `std init` a autor „Claude“ | dinosaurus | opraveno |
| Spojení deníku (`$0` v awk) | barrandov, soustava200, xengine, boy-usecases | opraveno: `std share`; text skillu a repa sjednocený |
| Výběr lekcí k tématu | voxelizer, boy-usecases | opraveno: `session start` ukáže nejvýš 5; dělení souboru ne |
| C2 shoda čísla jen se stejným jménem | barrandov | zamítnuto: skryla by opsanou konstantu; náhodné shody kryje cíl 5 |
| B1 volnější mez pro `tools/` | barrandov | zamítnuto: nástroje čte táž AI se stejným kontextem |
| Viditelnost repa proti `distribution` | boy-usecases, pdf-boy | na 1.5: potřebuje síť; do té doby `gh api … --jq .private` ručně |
| Osobní údaje ve zkušebních datech, kontrola úniku nad deníkem | pdf-boy | na 1.5 |
| Mutační testy (K4), kontrola tvrzení (K5) | plán 1.4 | na 1.5 |
| F3 `calls` × `ranges`, rozpočet výstupu z `budgets`, obsah × kód | voxelizer, xengine, mortal | na 1.5 |
| Pohyb závislý na snímcích (B/C) | voxelizer | na 1.5 |
| Hák před commitem | barrandov | na 1.5, zatím `session end` |
| Anglické texty šablony std-shell | mortal | na 1.5 |
| Společná pravidla sady nástrojů, rozpočet kroků | pdf-boy | na 1.5 |
