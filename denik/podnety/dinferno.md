# Podněty z projektu Dinferno (repo Strategie)

## 2026-12-22 · dinferno · F4 · falešný poplach
- Co audit řekl: `dist_mb=714.8, dist_files=1811`, vstup `out/Dinferno.html`.
- Co je v kódu: projekt má `std.dist_dirs: ["dist"]`, složka `out/` je v `.gitignore` a drží zkušební sestavení, snímky a protokoly.
  `scan.py:37` ale vlastní seznam jen přidá k výchozím jménům (`DIST_DIRS | extra_dist`), takže `out` platí vždy.
- Návrh: když projekt `dist_dirs` uvede, použít jen je.
- Stav: otevřený

## 2026-12-22 · dinferno · F5 · falešný poplach
- Co audit řekl: `adaptive=0`.
- Co je v kódu: `src/game/quality.js` měří snímky i čas karty a mění rozlišení v 7 stupních, pak ubírá stíny a částice. Slova, která
  kontrola hledá (`dynamicRes`, `resolutionScale`…), v české verzi nejsou.
- Návrh: přijmout i čtení času snímku spojené se změnou velikosti cíle (`setSize`, `meritko`, `rozliseni`), nebo atestaci.
- Stav: otevřený

## 2026-12-22 · dinferno · E1, E4 · falešný poplach
- Co audit řekl: „chybí: hudba a efekty zvlášť“, „obnovení: ne“.
- Co je v kódu: schéma `src/core/settings.js` má zvlášť `hlasitost`, `hudba`, `zvuky`, `hlasy`; metoda `reset()` vrací výchozí a volá ji
  tlačítko v `src/ui/menu_nastaveni.js:42`.
- Návrh: E1 uznat dvě položky typu `range` v sekci zvuku (`hudba|music` a `zvuky|efekty|sfx`), E4 uznat `reset()` v souboru, který je
  uvedený jako `std.settings_schema`.
- Stav: otevřený

## 2026-12-22 · dinferno · std map · chybějící kontrola
- `docs/MAP.md` bere účel souboru z prvního komentáře `//` nebo `#`. Skripty Pythonu, které začínají dokumentačním řetězcem `"""…"""`, mají
  sloupec účelu prázdný.
- Návrh: u `.py` číst i první dokumentační řetězec.
- Stav: otevřený

## 2026-12-22 · dinferno · B1 · nápad
- Styly jdou rozdělit bez rizika: soubor rozřezat podle oddílů, spojit importem v daném pořadí a porovnat text po odstranění mezer a
  komentářů (shoda = nic se nezměnilo). U simulace stejně dobře funguje shoda dvou celých partií se stejným semínkem před a po.
- Stav: námět do `references/antipatterny.md`

## 2026-12-22 · dinferno · J1 · chybějící kontrola
- Co se stalo: deník měl 28 platných záznamů a J1 i J2 svítily zeleně, jenže záznamy vznikly ve čtyřech dávkách zpětně. Mezi 17:55 a 22:15
  nebylo nic, i když v tu dobu přibylo sedm commitů. Všiml si Ondřej, ne audit.
- Návrh: nová měkká míra `journal_gap_min`: nejdelší doba mezi dvěma záznamy, uvnitř které jsou commity do zdrojáků (z `git log`), cíl 90,
  mez 240 minut. Zpětné záznamy se štítkem `zpetne` mezeru nezavírají.
- Hotová obdoba v projektu: `tools/denik.mjs` (30 řádků, bez závislostí) v `npm test`, spadne, když se kód mění a deník mlčí přes 90 minut.
- Stav: otevřený

## 2026-12-22 · dinferno · E2 · falešný poplach a námět
- Registr v češtině (`src/ui/ovladani.js`) audit pozná podle jména, ale jen když soubor sám obsahuje `code ===` nebo `case 'KeyX'`. Tabulka
  s `kody: ['KeyB']` a `Map` se jako registr nepočítá.
- Námět do antipatternů: nápověda k ovládání psaná zvlášť od obsluhy se rozejde. Tady klávesa G volala metodu, která neexistovala, a v
  nápovědě chyběla; společná tabulka a zkouška to našly hned.
- Stav: otevřený

## 2026-12-23 · dinferno · ráčna · výjimka s datem ji nezastaví
- Co se stalo: archiv původních modelů (`assets/mod_puvodni`, záměr na přání Ondřeje) shodil A2 z 1,00 na 0,00. Výjimka s důvodem a datem do
  2027-03-31 v `.std/waivers.json` platí a zpráva ji u A2 ukazuje, `std check --ratchet` ale dál hlásí regresi a vrací 1.
- Důsledek: před `std accept` nejde poznat, jestli ráčna hlásí jen vyjmutý standard, nebo i novou chybu.
- Návrh: v `ratchet()` přeskočit standardy s platnou výjimkou, nebo je vypsat zvlášť („vyjmuto do …“) a návratový kód neměnit.
- Stav: otevřený
- 2026-12-25 K1: balíček `praat-parselmouth` se importuje jako `parselmouth`, kontrola ho i s requirements.txt hlásila jako chybějící. Přidat k aliasům (cv2, PIL, skimage…).
- 2026-12-25 K1 dobře našla 125 pevných cest do /home/claude v měřicích skriptech; na jiném stroji by žádný neběžel.

- **2026-12-26, `session end` hlásí „deník mlčel 927 min od 13:48“, i když od té doby přibylo 20 záznamů.** Sešna měla přestávku kvůli limitu (15:02 až 4:14)
  a deník slitý ze dvou větví nemá záznamy seřazené podle času. Mezera by se měla počítat ze seřazených časů a zápis `session start` by měl měření začít znovu.

- **2027-01-02, spojení větví zdvojí řádky deníku.** `merge=union` nechá obě strany, takže po `git merge` byly v `.std/journal.jsonl` 4 řádky dvakrát (274 → 270) a výtah
  počítal víc záznamů a minut, než jich je. `.std/digest.*` a `docs/MAP.md` se při každém spojení hádají, přestože jsou generované. Návrh: `std digest` by měl shodné řádky
  přeskočit a skill v §8 říct postup po spojení: deník pročistit, `std digest .`, `std map .`, lekce srovnat ručně na 40 řádků.
