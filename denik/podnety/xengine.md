# Podněty z xEngine

## 2026-12-05 · xengine · F4 · nápad
- Co audit řekl: rozpočet výstupu `entry_mb=29.9` (mez 10 / 30 MB), plnění 0,01.
- Co je v kódu: Ondřejovo rozhodnutí D-054 (`docs/DECISIONS.md`, `docs/06_ROZPOCTY.md`): hra smí mít až 80 MB jako jeden HTML s daty (textury v base64, zapečené světlo). Mez 30 MB je pro xEngine záměrně jiná.
- Návrh: F4 ať čte meze z `project.json` (např. `budgets.output: { entry_mb, dist_mb }`), jako to šablona dělá pro `budgets.low`. Teď v projektu výjimka F4 do 2027-06-30 s odkazem na D-054.
- Stav: otevřený

## 2026-12-05 · xengine · F4 · falešný poplach
- Co audit řekl: `entry_mb=29.9` ze `dist/xlab_gen.html`.
- Co je v kódu: `dist/` je v `.gitignore`; soubor zůstal v pracovním stromu po sloučení nanečisto s balíky sešny B z 25. 11. V čerstvém klonu je F4 „netýká se“ (výstup nenalezen), v pracovním stromu po buildu 0,01. Výsledek kontroly tak závisí na tom, co kdo naposledy sestavil.
- Návrh: počítat jen výstup sledovaný gitem, nebo výstup z `std.dist_dirs` s datem buildu v detailu; necommitovaný starý `dist/` aspoň označit.
- Stav: otevřený

## 2026-12-05 · xengine · F3 · falešný poplach
- Co audit řekl: „nástroj existuje (.std/waivers.json), měření nezapsáno“.
- Co je v kódu: detekce přítomnosti nástroje (`_attest_or_presence`, regex `budget|rozpoč`) prohledává i `.std/`; našla slovo „rozpočet“ v důvodu výjimky F4. Dřív ukazovala na `CLAUDE.md`. Skutečný nástroj je `src/app/bench.js` (`?bench` hlásí volání a trojúhelníky).
- Návrh: z hledání vyřadit `.std/` a dokumenty (`*.md`), pro F3 hledat v běhovém kódu jako F2 (`_rt(repo)`).
- Stav: otevřený

## 2026-12-05 · xengine · deník (§5 SKILL.md) · nápad
- Co pravidlo říká: na konci sešny zkopírovat `.std/journal.jsonl` do `STANDARDS/denik/journal/<projekt>.jsonl` (přepsat).
- Co je v projektu: xEngine má tři souběžné větve (svodná `main`, `sesna-a`, `sesna-b`), každá s vlastními řádky deníku, sloučené až při sloučení vlny. Přepsání z jedné větve smaže řádky ostatních.
- Návrh: v SKILL.md a v šabloně CLAUDE.md přenášet spojením řádků bez duplicit (`awk '!s[$0]++' cíl zdroj > tmp && mv tmp cíl`), případně `std journal push <repo> <STANDARDS>`. xEngine to tak má v `CLAUDE.md` (oddíl Standardy).
- Stav: otevřený
