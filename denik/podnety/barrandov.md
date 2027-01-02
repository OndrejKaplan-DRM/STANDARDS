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

## 2026-12-24 · barrandov · E2 · falešný poplach
- Co audit řekl: „registr: není; klávesy mimo registr: shell/main.cjs, src/ui.js“, `reserved_keys=2`.
- Co je v kódu: `src/klavesy.js` je jediný seznam kláves pro obsluhu, nápovědu i popisky tlačítek. `REGISTRY_RE` zná `keymap|keys|bindings|ovladani|controls|input`, české `klavesy` ne. F11 obsluhuje jen okno programu pro Windows (tam prohlížeč není) a podruhé je v textu nápovědy; `e.key === 'Enter'` v `ui.js` je potvrzení vyhledávacího pole.
- Návrh: přidat do vzoru `klavesy`, `klaves\w*`; rezervované klávesy nepočítat v souborech s `BrowserWindow` ani uvnitř `<kbd>`; klávesy uvnitř `input.onkeydown` nebrat jako roztroušené.
- Stav: otevřený

## 2026-12-24 · barrandov · F5 · falešný poplach
- Co audit řekl: `adaptive=0`.
- Co je v kódu: `src/start.js:28` zmenšuje a zvětšuje `app.scale` podle doby snímku (volba „Rozlišení podle výkonu“ v nastavení), `src/main.js:52` ho násobí do `setPixelRatio(d)`. Vzor hledá `scale` přímo uvnitř závorky volání.
- Návrh: uznat i proměnnou, jejíž přiřazení na stejném řádku nebo o pár řádků výš obsahuje `scale`.
- Stav: otevřený

## 2026-12-24 · barrandov · C2 · zčásti falešný poplach
- Co audit řekl: `pi_literals=19`, sdílené literály 1.45 a 1.55 ve více souborech.
- Co je v kódu: výskyty `6.28…` byly oprávněný nález, opravené na `2 * Math.PI` (C2 0,00 → 0,67). 1,45 a 1,55 jsou ale náhodné shody (výška okna, mez poměru stran, šířka vozu), ne jedna hodnota na více místech.
- Návrh: shodu literálu počítat, jen když je stejné i jméno proměnné nebo klíče.
- Stav: otevřený

## 2026-12-24 · barrandov · `std map` · chybějící podpora
- Co se stalo: v `docs/MAP.md` má 191 z 300 souborů místo účelu „—“. Všechny jsou v Pythonu a popis mají na prvním řádku jako docstring (`"""Střešní okna a sluneční panely…`); `_purpose` v `scripts/ops.py:103` zná jen komentáře `//`, `/*`, `#`, `<!--`.
- Návrh: na prvních osmi řádcích uznat i `"""text` a `'''text` (u `.py`).
- Stav: otevřený

## 2026-12-25 · barrandov · K1 (neznámá jména modulu) · falešný poplach
- Co se stalo: `src/traffic.js` má `import * as A from './assets.js'` a uvnitř metody místní `const A = this.lanes[…]`; kontrola hlásí „A.b neexistuje“, „A.length neexistuje“ (2×).
- Návrh: než se jméno hlásí, ověřit, že není zastíněné místní deklarací (`const|let|var A`, parametr funkce) ve stejném bloku.
- Stav: otevřený

## 2026-12-25 · barrandov · `std` · nápad: rozbor deníku jedním příkazem
- Co chybí: `std digest` sčítá témata a minuty, ale neukáže podíl záznamů v dávkách (4 a víc v jedné minutě), chyby bez zkoušky podle druhu příčiny a zralé návraty (`revisit`, jehož podmínka už nastala). Ručně to trvalo 15 minut nad 372 záznamy.
- Návrh: `std analyze [repo]` → podíl dávek po dnech, rodiny příčin podle klíčových slov v poli `why` (podklad, snímek, vrstvy, pořadí kroků, číslo od oka, přesnost čísel, sdílený přepínač), zralé návraty a seznam `ref`, které neexistují.
- Doklad: Barrandov 25. 12. 2026: dávky 160 z 372, jeden zapomenutý návrat (636, −195), sedm odkazů `ref` vede na větu místo na soubor.
- Stav: otevřený

## 2027-01-02 · barrandov · K1 · falešný poplach trvá, obejitý výjimkou
- Co audit řekl: `src/traffic.js:70 A.b neexistuje`, brána S2 jen částečně. Je to totéž zastínění jako 2026-12-25; v projektu výjimka do 2027-06-30.
- Návrh: po opravě kontroly výjimku v Barrandovu zrušit.
- Stav: otevřený

## 2027-01-02 · barrandov · G · chybějící kontrola: zkouška, která vypíše chybu a skončí nulou
- Co se stalo: `test/hra.mjs` psal `✗`, ale chyběl `process.exit`; výpis vydání vypadal v pořádku.
- Návrh: u souborů ve složce zkoušek hledat výpis neúspěchu (`✗`, `FAIL`, `CHYBA`) bez nenulového návratového kódu.
- Stav: otevřený

## 2027-01-02 · barrandov · skill · uložený sw-standardy je 1.3, repo 1.4.0
- Návrh: hlavní sešna STANDARDS navrhne Ondřejovi aktualizaci skillu, ať obě verze souhlasí.
- Stav: otevřený
