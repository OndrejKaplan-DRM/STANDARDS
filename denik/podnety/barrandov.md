# Podněty z Barrandova

První proutek 2026-12-22 (sw-standardy 1.3.0, etapa S2). Repo: simulace sídliště v prohlížeči (three.js), generátor světa v Pythonu, projekt pro Unreal, obal Electron.

## 2026-12-22 · barrandov · G4 · falešný poplach
- Co audit řekl: `boot_check=0`, chybí kontrola WebGL2 před vytvořením rendereru.
- Co je v kódu (`src/start.js:8`): `const g = canvas.getContext('webgl2'), e = g?.getExtension(…); … if (!g) return null;` a při `null` čitelná hláška místo černé obrazovky. Vzor `!\s*\w*gl\b` čeká proměnnou končící na „gl“ a podmínku hned za voláním.
- Návrh: uznat i `getContext('webgl2')` + kdekoli dál ve funkci `!<stejná proměnná>` (jméno vzít z přiřazení), případně `?.getExtension` na výsledku.
- Stav: otevřený

## 2026-12-22 · barrandov · I2 · falešný poplach
- Co audit řekl: „CC BY bez uvedení autorů v aplikaci“.
- Co je v kódu (`src/ui.js:24`): okno nápovědy s oddílem „Původ dat“ jmenuje autory i licence (IPR Praha CC BY 4.0, Panoramax CC BY-SA 4.0, ČÚZK, OpenStreetMap ODbL).
- Návrh: kromě slov „O aplikaci / credits / Autoři“ uznat „původ dat“, „zdroje“, „licence“, nebo přímo text `CC BY` či `©` uvnitř běhového kódu.
- Stav: otevřený

## 2026-12-22 · barrandov · deník (`std log bug`) · chyba nástroje
- Co se stalo: do pole `env` záznamu se zapsal celý slovník `project.json → env`, který u tohoto projektu popisuje proměnné prostředí (`"BARRANDOV_DATA": "stažené podklady"`). Každá chyba tak nese čtyři zbytečné věty a verze nástrojů chybí.
- Návrh: brát jen hodnoty, které vypadají jako verze, nebo pojmenovat klíč jinak (`tools`), a popis proměnných prostředí nechat na `env`.
- Stav: otevřený

## 2026-12-22 · barrandov · B1, A · nápad
- Co je v repu: 60 % kódu je generátor dat (`tools/`), běží jednou za čas a v aplikaci není. Audit ho váží stejně jako běhový kód, takže nejdelší soubor (`tools/gen2/stavby.py`, 1 158 řádků) sráží B1 celé aplikaci.
- Návrh: v reportu rozlišit běhový kód (`src`) a nástroje (`tools`), aspoň dvěma řádky u B1 a B2; mez pro nástroje volnější.
- Stav: otevřený

## 2026-12-22 · barrandov · SKILL.md §5 · chyba v příkazu, podruhé
- Co se stalo: skill vyvolaný jako příkaz s argumenty přišel se spojením deníků ve tvaru `awk '!s[Kristino,]++' …`: za `$0` se dosadí první slovo argumentu. Lekce o tom v `denik/lessons.md` už je, SKILL.md ale opravený není.
- Dopad: s čárkou skončí awk chybou a nic se nestane; s jednoslovným argumentem (`/sw-standardy audit`) je `audit` prázdná proměnná, awk vypíše jen první řádek a `mv` jím deník přepíše.
- Návrh: psát `$(0)`; pro awk je to totéž a dosazení to nepozná (ověřeno v mawk), nebo podpříkaz `std journal merge <cíl> <zdroj>`.
- Stav: otevřený

## 2026-12-22 · barrandov · deník · nápad (ověřeno v projektu)
- Co se stalo: pravidlo „zapisuj při události“ jsem nedodržela, protože nic nevynucovalo zápis: 19 záznamů v pěti chvílích a dvě hodiny nic.
- Návrh: `std init` ať přidá `tools/hooks/pre-commit` z Barrandova (uložení kódu bez nového záznamu od posledního uložení neprojde, drobnosti přes `DENIK=drobnost`) a `git config core.hooksPath`. Je to měřitelná zábrana podle zásady 1.
- Stav: otevřený

## 2026-12-22 · barrandov · G3 · nápad
- Test, který hlídá opravenou chybu, bývá i jinde než v `test/` (tady `tools/uzly/kontrola.py`, pravidla světa). G3 ho uzná, jen když je v `ref` slovo „test“. V projektu vyřešeno společným `test/svet.py`; do popisu standardu by stálo za to napsat, že se počítá odkaz na jakoukoli zkoušku spustitelnou jedním příkazem.
- Stav: otevřený
