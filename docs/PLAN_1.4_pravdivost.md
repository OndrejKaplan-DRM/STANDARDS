# Plán 1.4 a 1.5: kategorie K „Pravdivost“ (de-slopper)

Stav: **schváleno Ondřejem 2026-12-07 01:25; 1.4.0 hotová 2026-12-25 (K1, K2, K3, K6, K7 a kontrolor), K4 a K5 čekají na 1.5.** Pilot
místo FireLabu proběhl na řadě Boy (noční zadání 2026-12-24). Vzniklo z rozboru „amatérismy vibe-coded softwaru a
AI de-slopper“ (sešna STANDARDS 2026-12-05 až 07, předávka `claude/STANDARDS_predavka_2026-12-07_cast*.md` v projektu
Experiments).

## Rozhodnutí (Ondřej, 2026-12-07 01:25)

| Otázka | Volba |
|---|---|
| Kategorie K | (a) STANDARDS 1.4 s K1, K2, K3, K6, K7 hned; K4 a K5 ve 1.5 |
| Pilot | (a) FireLab |
| Mutace (K4) | (a) jen změněné soubory (proti základně ráčny) |
| Kontrolor | (a) samostatný agent s čistým kontextem u brány S2 a výš |
| Licence FireLab a xEngine | „CC0 + MIT“ (výklad: `CC0-1.0 OR MIT`, varianta a z 2026-12-05; provede vlastník repa) |

## Proč (data, 2026-12-07)

- Veracode: 45 % úloh se zranitelností (2025), říjen 2026 zlepšení na 62 % bezpečných, spodek 44–50 %; XSS 15 %.
- CodeRabbit (12/2025, 470 PR): AI PR 10,83 nálezu proti 6,45 (1,7×), logika 1,75×, údržba 1,64×; stejné typy chyb jako u lidí, jen častěji.
- GitClear 2026: duplikované bloky +81 %, konstrukce maskující chyby +47 %; 2024 poprvé víc kopírování než přesunů.
- GitGuardian 2026: commity se spoluautorem Claude Code 3,2 % s tajemstvím proti 1,5 %.
- Spracklen a kol. (USENIX Security 2025): vymyšlené balíky 5,2 % komerční, 21,7 % open-source modely.
- METR (2025): vývojáři čekali +24 %, odhadli +20 %, byli o 19 % pomalejší → pocit není měřidlo.
- Vlastní: xEngine krok 0,13–0,17 ms v sandboxu proti 0,64–3,50 ms na T460; FireLab D-057 zelené testy, bílé plátno na HD 520;
  FireLab tiché NaN (`Object.assign` přepíše `mult`), `end: undefined` vypne zdroj.

Teze: slop není horší řádek, ale **rozdíl mezi tím, jak hotově kód vypadá, a tím, co je doložené**. De-slopper proto
nesmí být kosmetika (mazání komentářů, přejmenování), detektor autorství ani přepis od nuly.

## Co STANDARDS už pokrývá

C5 tajemství, I3 lockfile a CDN, I4 eval a innerHTML, D1 úklid, D2 cyklus × N, D4 ztráta kontextu, D5 ořez dt,
B1/B2/B5 délky a zakomentovaný kód, C1/C3 schéma nastavení, C2 magická čísla, F2 měření na slabém stroji,
G3 chyba má test, J1–J5 deník, ráčna, výjimky, atestace.

## Kategorie K (návrh metrik; meze kalibrovat na reálných repech)

| ID | Název | Metrika (soft / hard) | Jak | Verze |
|---|---|---|---|---|
| K1 | Importy a API existují | `unresolved_imports` 0 / 1; `unknown_api` 0 / 3 | holé importy proti `package.json` a lockfile, relativní proti souborům; `THREE.X` a členy Rapieru proti exportům nainstalované verze v `node_modules` (bez instalace „netýká se“) | 1.4 |
| K2 | Duplikace | `dup_blocks_per_kloc` 1 / 5 | otisky normalizovaných bloků ≥ 6 řádků (winnowing), testy a generovaná data mimo | 1.4 |
| K3 | Spolknuté a maskované chyby | `swallowed` 0 / 5 | prázdný `catch`, `catch` jen s `console.*` bez návratu/stavu, `.catch(() => {})`; `?? 0` a `\|\| 0` ve výpočtu jen jako info | 1.4 |
| K6 | Deterministická simulace | `nondeterminism_in_sim` 0 / 3 | `Math.random`, `Date.now`, `performance.now`, `setTimeout` v `std.sim_dirs` (bez deklarace heuristika: soubory se `step(`/`update(` a fyzikou) | 1.4 |
| K7 | Žádný zástupný kód | `placeholders` 3 / 15 | `TODO/FIXME` u návratu konstanty, `not implemented`, `mock/dummy/fake/lorem` mimo testy | 1.4 |
| K4 | Testy umí padnout | `surviving_mutants_pct` 10 / 40 | mutace jen ve změněných souborech proti základně (otočit podmínku, změnit konstantu, smazat volání), spustit `std.test`; potřebuje determinismus (K6) | 1.5 |
| K5 | Tvrzení mají důkaz | `unsupported_claims` 0 / 5 | tvrzení s čísly a slovy „otestováno, fps, ms, MB, funguje offline“ v README, CHANGELOG, commitech proti deníku a atestacím | 1.5 |

Úrovně (návrh): S0 vše vypnuto; S1 K1 brána, ostatní info; S2 K1 brána, K2, K3, K6, K7 počítají; S3 i K4 a K5 počítají.

## Kontrolor (SKILL.md, 1.4)

U brány S2 a výš, před `std accept`: samostatný agent s čistým kontextem dostane report, diff od základny a seznam tvrzení
a u každého nálezu a tvrzení vrátí potvrzeno / vyvráceno / nelze ověřit. Autor oprav ho nesmí ovlivnit (žádné shrnutí
„co jsem udělala“). Neshoda jde do deníku jako `warn`.

## Tvrdá pravidla de-slopperu

- Nikdy neupravit test, aby prošel.
- Nemazat nic, co nejde doložit jako mrtvé (dynamické importy, volání z HTML, ladicí rozhraní typu `__fire`).
- Automaticky jen mechanické a doložené opravy; zbytek jako návrh s diffem; každá oprava test červený → zelený.
- Měření na cílovém stroji se neautomatizuje: atestace s datem.

## Rizika

- Falešné poplachy (1.0–1.3 jich opravila 15+): každá kontrola s případem v samotestu, kalibrace na 2+ repech.
- Obcházení vzoru (`catch(e){ log(e) }`): proto K4 a chování za běhu nad vzory.
- Cena mutací: jen změněné soubory, strop času.
- Smysl kódu a UX stroj nezjistí.

## Postup 1.4

1. Kód K1, K2, K3, K6, K7 v `chk_truth.py` (nový modul, < 600 ř.), stdlib.
2. Samotest: nastražené případy + falešné poplachy (`catch` s opravou stavu, `Math.random` v UI, TODO v komentáři bez kódu).
3. Kalibrace: FireLab (pilot), xEngine, SlunecniSoustava2026, Screenshoter, STANDARDS.
4. `standards.json` 1.4.0, CHANGELOG, `references/proc.md` (kalibrace 4), SKILL.md (kontrolor, počty standardů).
5. Pilot FireLab: projektová sešna FireLabu opraví nálezy na své větvi; hlavní sešna jen nástroj.
