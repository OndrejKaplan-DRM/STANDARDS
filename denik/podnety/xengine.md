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

## 2026-12-06 · xengine (xEngineMerge) · A4 · falešný poplach
- Co audit řekl: „nejširší složka: packs/kit_lab/prefabs (343)“, `dir_width` 343 proti mezi 50 / 200 → A4 0,00.
- Co je v kódu: `packs/kit_lab/prefabs/*.json` jsou data (prefaby xSpace generované xForge), ne kód. Mez pro datové složky (`asset_dir_width` 300 / 1000) by je pustila; JSON se ale do assetů nepočítá.
- Návrh: JSON (a jiná data) v `packs/`, `dataset/`, `data/` počítat do `asset_dir_width`, nebo dát projektu `std.data_dirs`. V projektu výjimka A4 do 2027-06-30.
- Stav: otevřený

## 2026-12-06 · xengine (xEngineMerge) · ráčna · nápad
- Co audit řekl: „Regrese proti základně: A4 1.00 → 0.00, F4 1.00 → 0.00“ i když oba standardy mají platnou výjimku (`.std/waivers.json`).
- Co je v projektu: po sloučení obsahu sešny B (sady prefabů, hra 31 MB podle D-054) je zhoršení vědomé a výjimkou kryté; ráčna ho přesto hlásí jako regresi a vrací 1.
- Návrh: standard s platnou výjimkou z ráčny vynechat (nebo hlásit zvlášť jako „kryté výjimkou“).
- Stav: otevřený

## 2026-12-18 · xengine (xEngineMerge) · J1 · nápad
- Co audit řekl: „55 záznamů, neplatných 1“ → J1 0,50 a regrese v ráčně; který řádek a proč, neřekl.
- Co je v projektu: ručně psaný záznam s druhem `cost`. CLAUDE.md projektu (podle SKILL.md §5) vyjmenovává „nečekanou cenu“ jako událost do deníku, ale `KINDS` takový druh nemá, takže sešna sáhla po vlastním slově.
- Návrh: (a) v hlášení J1 uvést číslo řádku a důvod z `journal.validate`; (b) buď druh `cost`, nebo v SKILL.md §5 a šabloně CLAUDE.md napsat, že nečekaná cena je `warn` (případně `note`).
- Stav: otevřený
