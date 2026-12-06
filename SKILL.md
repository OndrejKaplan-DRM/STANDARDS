---
name: sw-standardy
description: Standardy Ondřejových webových aplikací a her (Three.js/JS): audit 50 standardů po etapách S0–S3, „mávnutí proutkem“ (std check → opravy podle priority), panel std-shell, deník pokusů s výtahy. Při #Standards, auditu, zakládání nebo zprofesionalizování projektu.
---

# Standardy softwaru (sw-standardy 1.3)

Živá verze a globální deník: **github.com/OndrejKaplan-DRM/STANDARDS** (kořen repa = kořen skillu). V nové sešně: `add_repo` (owner `OndrejKaplan-DRM`, repo `STANDARDS`, přístup push), mělký klon a pak `python3 STANDARDS/scripts/std.py …`. Uložený skill může být starší než repo: když se liší `version` v `standards.json`, platí repo. Commity jako `Kristína (Claude) <noreply@anthropic.com>` s atribučními řádky ze systémové připomínky.

Nástroj: `python3 <skill>/scripts/std.py` (dále jen `std`). Jen standardní knihovna Pythonu 3.9+, audit repa trvá 1–2 s, v auditovaném repu nic nespouští a zapisuje jen do `.std/`. Katalog 50 standardů je v `standards.json` (jediný zdroj pravdy; `std list` ho vypíše jako tabulku).

## 0. Kdy

- Ondřej napíše **#Standards**, „uplatni standardy“, „zprofesionalizuj“, „audit“, „mávni proutkem“.
- Zakládá se nový projekt → `std init`.
- Začátek a konec vývojové sešny v repu, které má `.std/` → deník.
- Před sdílením nebo vydáním (etapa S2, S3).

Ne pro: cizí hru před archivací (nejdřív skill `prevzeti-cizi-hry`), jednorázové skripty, dokumenty.

### Když jsi projektová sešna (souběžně s hlavní sešnou STANDARDS)
Připoj projekt i STANDARDS. Postupuj podle §3 a §5 v projektu. Ve STANDARDS zapisuj jen `denik/journal/<projekt>.jsonl`, ověřené lekce do `denik/lessons.md`, `denik/global.md` (vygenerovat) a podněty do `denik/podnety/<projekt>.md` (falešné poplachy, chybějící kontroly, nápady). Skripty, `standards.json` a tento SKILL.md neměň; falešný poplach v projektu obejdi výjimkou s důvodem a datem. Před pushem `git pull --rebase`. Pravidla: `STANDARDS/CLAUDE.md` → Souběžné sešny.

## 1. Deset zásad

1. Standard je **měřitelná zábrana**, ne přání. Co nejde změřit automaticky, je atestace s datem (`std attest`).
2. **Etapa určuje přísnost.** Skica S0 nic nebrzdí, brány se zapínají s etapou.
3. **Měkké meze:** mezi cílem (`soft`) a mezí (`hard`) plnění klesá plynule; brána padá až za tvrdou mezí.
4. **Ráčna, ne perfekcionismus:** po `std accept` se nic nesmí zhoršit. Cíl je splnit křivku etapy, ne 100 %.
5. **Zdroj → odvozená data → výstup.** Ruční úprava výstupu je chyba; výstup jde vyrobit jedním příkazem.
6. **Hlavní čtenář repa je AI** s omezeným kontextem: krátké soubory, mapa projektu, CLAUDE.md.
7. **Jeden zdroj pravdy** pro každou hodnotu: schéma nastavení, `project.json`, `credits.json`. Nic se nekopíruje.
8. **Co se vytvoří, má úklid.** Důkaz je test cyklu, ne dobrý pocit.
9. **Neúspěch je podmíněný** (`env` + `revisit`). Nic se nezavrhuje navždy.
10. **Adopce před vnucením:** existující konvence (DECISIONS.md, xShell, dokument rozpočtů) se mapují, ne přepisují.

## 2. Etapy a křivka

| Etapa | Typicky | Počítá se | Křivka (podíl splněných na 100 / ≥ 75 / ≥ 50 %) | Brány |
|---|---|---|---|---|
| S0 Skica | nápad na jedno odpoledne | 1 | 0 / 0 / 0 | C5 tajemství |
| S1 Prototyp | hraje se to, ukazuje se blízkým | 13 | 10 / 25 / 50 % | C5 |
| S2 Produkt | sdílím, dlouho rozvíjím | 45 | **25 / 50 / 75 %** (Ondřejovo rozdělení) | 8: A3 velikost, A5 hygiena, C5, G1 test, G2 build, H1 manifest, H5 README a CLAUDE.md, J5 výjimky |
| S3 Vydání | veřejně nebo komerčně | 50 | 50 / 75 / 90 % | 26, navíc mj. A1, B3, C1, D2 test cyklu, E1 panel, E2 klávesy, F2 měřený výkon, I1–I4 licence a bezpečnost |

Etapu určuje Ondřej (`project.json` → `std.stage`). Když ji neřekl: nový nápad S0, hratelný prototyp S1, projekt s repem a více sešnami S2. Etapu **nikdy nesnižuj**, aby audit prošel; na sporný standard dej výjimku s důvodem a datem (`std waive`).

## 3. Mávnutí proutkem (hlavní postup)

1. **Naváž.** Přečti `.std/lessons.md` a v `.std/digest.md` sekce Varování a Znovu zvážit (≤ 2 000 tokenů). Je-li připojené repo STANDARDS, i `denik/lessons.md` (lekce přes všechny projekty).
2. `std session start "standardy" --repo <repo>` a `std check <repo>` → krátký text + `.std/out/report.html`.
3. **Ukaž Ondřejovi:** verdikt jednou větou, křivku, 5 doporučení (std je řadí: padlé brány, neověřené brány, pak největší zisk na jednotku úsilí) a pošli report. Zeptej se rychlou volbou: a) opravit všech 5, b) jen brány, c) vyberu sám. Když už řekl „proveď“, nečekej.
4. **Ověř nález v kódu**, hlavně u kontrol `heur` a `semi`. Falešný poplach → oprav kontrolu ve STANDARDS (+ případ v samotestu), ne projekt; do deníku projektu `std log warn`. V prvních dvou proutcích (FireLab, xEngine) bylo 6 falešných poplachů, všechny odhalilo právě tohle čtení kódu.
   Kde je `node`, pusť `std check --eslint`: délky funkcí, složitost, nepoužité symboly, eval a console bere ze syntaktického stromu (jen vestavěná pravidla ESLintu přes `npx`). Ráčna srovnává jen stejný zdroj měření.
5. **Opravuj po kategoriích**: brány → úsilí 1 → zbytek. Po každé kategorii testy projektu a `std check --ratchet` (vrací 1 při regresi). Žádná oprava nesmí zhoršit jiný standard.
6. **Zastav se**, když je křivka etapy splněná. Zbytek do `TODO.md`. Proutek zabere nejvýš 20 % sešny, pokud Ondřej nechce víc.
7. `std accept` (nová základna), záznamy `std log dec/exp`, `std session end "…"`, commit.

Report pro Ondřeje: jedna stránka, nahoře ✓ nebo ✗ a proč, pod tím křivka s čárou cíle, „Co udělat teď“, 10 dlaždic kategorií s barevnými tečkami a tabulka všech 50 standardů s detailem.

## 4. Nový projekt

```text
std init <repo> --stage S0 --shell --docs
std init <repo> --stage S2 --minimal     # repo s vlastníky oblastí: jen project.json a .std/
```

Typ projektu `--type app | library | tool` (výchozí `app`): knihovna (vkládá se do cizích aplikací) nemá panel, dev režim, profily ani rozpočet snímku a `demo/`, `examples/` se nepočítají do jejího kódu; nástroj (příkazová řádka, skript, skill) nemá ani smyčku, klávesy a kontrolu WebGL. Seznam v `standards.json` → `types`. Typ je lepší než hromada výjimek se stejným důvodem.

Vytvoří `project.json` (co je v `package.json`, nekopíruje), `.std/` (deník, výjimky, atestace), doplní `.gitignore`, se `--shell` zkopíruje `std-core.js` a `std-shell.js` do `src/std/`, s `--docs` README, CLAUDE.md, CHANGELOG.md a `credits.json`. Nic nepřepisuje. Pak doplň `author`, `license`, `ai.models` a `profiles` (vzor `templates/project.example.json`). Kostra zapojení panelu: `templates/demo.html`.

## 5. Deník (podrobně v references/denik.md)

```text
std session start "co dnes" --repo .
std log exp "LOD ohně" --res fail --why "blikání L2→L3" --revisit "three>=0.190|firefox|2027-06" --imp 4 --tags lod,fire
std log dec "Rapier místo cannon-es" --why "výkon a CCD" --alt "cannon-es, ammo"
std log bug "NaN v kolizi" --why "nulová normála" --ref test/t_nan.mjs
std log win "screenshoty jako mřížka 3×3" --why "9× méně obrázků v kontextu"
std session end "shrnutí"        # vygeneruje .std/digest.md
```

Chyba cizího nástroje nebo tohoto skillu není chyba projektu: `std log warn` (+ podnět), ne `bug` (jinak G3 hlásí chybu bez testu).

Zapisuj **při události** (pokus skončil, rozhodnutí, příčina chyby, nečekaná cena, osvědčený postup), ne podle hodin. 200 stejných pokusů = jeden záznam `--n 200`. Lekce (≤ 40 řádků, s rozsahem a důkazem) piš do `.std/lessons.md`, když je za výtahem 50+ záznamů nebo na konci sešny.

**Deníky do STANDARDS automaticky (rozhodnutí Ondřeje 2026-12-05).** Na konci **každé** sešny v projektu s `.std/` (připoj STANDARDS přes `add_repo`, když ještě není): zkopíruj `.std/journal.jsonl` do `STANDARDS/denik/journal/<id projektu>.jsonl` (přepsat), spusť `std digest --global STANDARDS/denik/journal --out STANDARDS/denik/global.md`, ověřené lekce s rozsahem „všude“ přenes do `STANDARDS/denik/lessons.md`, commit a push do STANDARDS. Neptej se, je to stálé pravidlo.

**Nové repo = připojit ke STANDARDS.** Jakmile projekt dostane git repo (nebo je zřejmé, že poroste), udělej v něm `std init --stage S1` a do jeho CLAUDE.md přidej oddíl „Standardy“: odkaz na `github.com/OndrejKaplan-DRM/STANDARDS`, příkazy `session start` / `session end` a pravidlo o kopírování deníku. Bez ptaní.

## 6. Adopce v existujících repech

| Repo má | Počítá se jako | Co udělat |
|---|---|---|
| `docs/DECISIONS.md` (xEngine, FireLab) | J1 úroveň 1, J3 splněno | nechat; nové záznamy už přes `std log` |
| vlastní panel (xShell) | E1, pokud má 5 prvků | nepřepisovat std-shellem |
| `docs/06_ROZPOCTY.md` | F1/F3 deklarace | měření doplnit atestací |
| `dist/` kvůli GitHub Pages | A1 porušení | `project.json` → `std.dist_committed: "GitHub Pages"`, nebo nasazení z větve |
| vlastní záznam verzí (xEngine `docs/STATE.md`) | H3 changelog | `std.changelog: "docs/STATE.md"` |
| vlastníky oblastí a sešny (xEngine) | — | `std init --minimal` na vlastní větvi `standardy`, nálezy jako návrh `docs/navrhy/N-301-…` rozepsaný podle vlastníků; do cizích oblastí se nezapisuje |
| jiné složky zdroje a výstupu | — | `std.src_dirs`, `std.dist_dirs` |
| schéma nastavení jinde | C1 | `std.settings_schema: "cesta"` |

## 7. Příkazy

| Příkaz | Co dělá |
|---|---|
| `std check [repo] [--stage S2] [--ratchet] [--json] [--eslint]` | audit, text, `.std/out/report.html` a `last.json`; `--eslint` přesná čísla ze stromu |
| `std accept [repo] [--eslint]` | uloží základnu pro ráčnu (pamatuje si zdroj měření) |
| `std list` | katalog 50 standardů a křivky |
| `std map [repo]` | `docs/MAP.md`: soubory, řádky, účel z prvního komentáře |
| `std stats [repo] [--release]` | `.std/stats.json` pro O aplikaci; `--release` zapíše `dist/BUILD.json` se SHA-256 |
| `std waive ID --reason … --until RRRR-MM-DD` | výjimka s expirací (J5) |
| `std attest ID hodnota [--key metrika] [--note …]` | měření, které skript neumí (F2, F3, D2); platí 90 dní |
| `std digest [repo]`, `std digest --global DIR --out FILE` | výtah projektu (L2), přes projekty (L3) |

## 8. Pasti

- Kontrola `heur` je odhad podle textu kódu. Před opravou ověř; neopravuj naslepo podle čísla.
- `semi` (D2, F2, F3) bez měření dostane nejvýš 0,5, i když nástroj existuje. Výkon se neměří ve swiftshaderu; jen počty z `renderer.info`.
- Mělký klon: `std stats` nevyplní počet commitů ani první commit (historie je neúplná). Tokeny jsou vždy „neznámé“, pokud je Ondřej nezadá.
- Soubory skillu jsou jen pro čtení. Deník, výjimky a atestace žijí v repu projektu.
- Proxy v sandboxu může odmítnout git tagy: H3 stačí verze v souboru + CHANGELOG.
- `standards.json` se v projektu neupravuje. Odchylka projektu = výjimka s datem nebo meze v `project.json` (`budgets`).
- Hloubka sama nevadí, vadí délka cesty: Windows (Průzkumník, Git for Windows bez `core.longpaths`) neunese cestu nad 260 znaků i s místem klonu. Kód 2–3 úrovně pod `src/`; generovaná data smí hlouběji, ale souřadnice patří do jména souboru (`0-0-3.webp`). Jména jen `A–Z a–z 0–9 . _ -`.
- Panel otevírá F10 a ⚙, ne Esc: Esc si bere prohlížeč (zámek myši, celá obrazovka). Ztráta zámku myši otevře pauzu sama.
- V artefaktu na claude.ai projde do stránky jen `#hash`, ne `?parametry` (FireLab D-057): dev režim i přepínače proto přes `#dev` (`urlFlags()` ve std-core čte obojí).
- Souběžné sešny zapisují do jednoho deníku: `.std/.gitattributes` s `journal.jsonl merge=union` (std init ho založí) spojí řádky při slučování bez konfliktu.
- Změny v cizím projektu dělej na větvi `standardy`, do `main` jen se souhlasem Ondřeje.

## 9. Soubory

| Soubor | Obsah |
|---|---|
| `standards.json` | 50 standardů: metriky, meze, úrovně pro S0–S3, náprava |
| `scripts/std.py` | CLI, skórování, křivka, doporučení, ráčna |
| `scripts/scan.py`, `chk_code.py`, `chk_app.py` | inventář repa, lexer JS, kontroly A–D a E–J |
| `scripts/journal.py`, `ops.py`, `report.py` | deník a výtahy; init, map, stats, výjimky, atestace; text a HTML report |
| `scripts/eslint_bridge.py` | volitelné napojení na ESLint (`--eslint`) |
| `scripts/selftest.py`, `test_shell.cjs` | samotest nástroje (57 kontrol) a panelu v Chromiu (19 kontrol) |
| `templates/std-core.js` | nastavení se schématem, registr kláves, disposer, smyčka, profil, kontrola při startu |
| `templates/std-shell.js`, `demo.html` | ovládací panel a ukázka zapojení |
| `templates/*` | project.example.json, credits.json, README.md, CLAUDE.md, CHANGELOG.md |
| `references/denik.md` | deník: kdy, pole, výtahy, lekce, globální deník |
| `references/antipatterny.md` | 42 amatérských chyb s nápravou a „v pořádku, když“ |
| `references/konfigurace.md` | 7 tříd hodnot, priority, hraniční případy, kolize |
| `references/zivotni-cyklus.md` | úklid, test cyklu, konec, smyčka, panel, zapojení do hry |
| `references/licence-a-puvod.md` | licence, O aplikaci, statistiky, realistická bezpečnost |
| `references/skalovani.md` | T460 vs. herní PC, rozpočty, měření, adaptivní kvalita |
| `references/proc.md` | proč je skill takový, kalibrace, předchůdci, změny skillu |

## 10. Údržba skillu

- Po změně kontrol: `python3 scripts/selftest.py` a `node scripts/test_shell.cjs` (Playwright). Obojí musí projít.
- Změna meze nebo nový standard: zvedni `version` v `standards.json`, zapiš do `references/proc.md` a překalibruj na aspoň dvou reálných repech (falešné poplachy jsou horší než chybějící kontrola).
- Nové antipatterny a pravidla jen z globálního výtahu (téma selhalo ve 2+ projektech).
