# Proč je skill navržený takhle (pro údržbu skillu)

Zdroj: Ondřejovo zadání „#Standards“ (2026-12-05), dvě iterace kritiky, kalibrace na repech xEngine, SlunecniSoustava2026 a FireClaudeOpus5.5.

## Co ze zadání zůstalo beze změny (dobré nápady)

- Měkké meze: ostrá čísla, ale plnění mezi cílem a mezí klesá plynule → každá metrika má `soft` a `hard`.
- Oddělení zdroje, odvozených dat a výstupu (A1). Nejcennější bod celého zadání.
- Nepovažovat chybu za konec: postup dostane víc šancí, slepá ulička je podmíněná (J2, `revisit`).
- Deník s cenou v čase, mírou rizika a předpoklady; hluboká paměť jako „varování“ (váha s podlahou pro imp 4–5).
- Sdílený deník přes projekty jako základ superskillu (L3).
- Neomezovat myšlenku v počátku → etapy S0–S3.
- Rozdělení 25/50/75 → zachováno jako **křivka etapy S2** (podíl standardů splněných na 100 / ≥ 75 / ≥ 50 %).
- Referenční slabý stroj T460 a otevřené dveře k silnému.

## Co se změnilo a proč

| Zadání | Změna | Důvod |
|---|---|---|
| Meze repa 10 úrovní, 5 000 souborů ve složce, 1 GB | 5/8 úrovní, 50/200 souborů (assety 300/1 000), 250 MB/1 GB, soubor 10/50 MB | původní meze by u tvých projektů nikdy nezabraly; GitHub varuje od 50 MiB a blokuje nad 100 MiB |
| Hloubka a šířka jako hlavní metrika | hlavní metrika je **délka souboru** (B1) a mapa (B3) | hlavním čtenářem repa je AI s omezeným kontextem |
| Všech 50 standardů rovnocenných, kvóta % | etapy + úrovně (vypnuto, info, počítá se, brána) + křivka | kvóta bez vah se dá splnit snadnými body; brány hlídají skutečné škody |
| „Aplikace zamete RAM“ | úklid prostředků, které GC neuvolní + test cyklu | v prohlížeči GC nevynutíš; GPU paměť a posluchače ano |
| Konec aplikace | obrazovka konce + uvolnění | stránka se sama zavřít nemůže |
| Dev režim heslem v konzoli | `?dev=1` / `__std.dev()` | heslo v klientu není ochrana |
| Detekce cizích úprav v aplikaci | integrita distribuce (SHA-256, oficiální URL, git) | kontrolu v klientu útočník smaže |
| Logy: 4 × 1 000 záznamů s mazáním do nižší kvality | surový deník navždy + odvozené výtahy | místo je levné, pozornost drahá; mazání ničí přesně informaci typu „Firefox“ |
| Zkratky `rp256a3` | krátké čitelné klíče + řízený slovník | git a gzip kompresi dělají samy; zkratky rozbijí grep |
| Zápis každých 5–10 minut | zápis při události | hodiny vyrábějí výplň |
| Krok přeřazení N = 100 ± 20 | stroj přepočítá vše za ms; kurátor lekcí po 50 záznamech | inkrementální přeřazování řeší problém, který skript nemá |
| TOP 100 chyb | 42 vzorů s „v pořádku, když“ | sto položek je číslo pro efekt, ne pro použití |
| Formáty souborů podle politiky Anthropicu | patří do F4 (hosting), ne do licencí | formát s autorským právem nesouvisí |

## Co v zadání chybělo (doplněno)

Testy (G1–G5), opakovatelný build (G2), mapa projektu pro AI (B3), cyklické závislosti (B4), ztráta WebGL kontextu (D4), pauza na pozadí a ořez dt (D5), přístupnost (E5), výjimky s expirací (J5), ráčna proti zhoršení, adopce existujících konvencí (xEngine už má CLAUDE.md, DECISIONS.md, xShell, rozpočty).

## Iterace 2: rizika vlastního návrhu a pojistky

| Riziko | Pojistka |
|---|---|
| Metanástroj přeroste aplikace | jen standardní knihovna, každý modul < 600 řádků, audit < 2 s; S0 počítá jen pár standardů |
| Falešné poplachy → únava z výstrah | kalibrace na 3 reálných repech; kontroly označené `heur` se před opravou ověřují v kódu; výjimky s expirací |
| Goodhartův zákon (optimalizace skóre) | brány jen tam, kde je skutečná škoda; skóre je trend, ne cíl; F2/D2 chtějí měření, ne přítomnost nástroje (strop 0,5) |
| Standardy se rozjedou mezi projekty | `standards.json` má verzi, projekt ji nese v `std.std_version` |
| Deník přeučí AI („Rapier je pomalý“) | rozsah, prostředí, jistota a důkaz u každé lekce; zobecnění až po 2 projektech |
| Skill přepíše existující konvence | adopce: DECISIONS.md = deník úrovně 1, xShell = panel E1, docs/06_ROZPOCTY.md = deklarace rozpočtu |

## Kalibrace (2026-12-05, etapa S2)

| Repo | Verdikt | Nejvýraznější nálezy |
|---|---|---|
| xEngine | křivka splněná, padá jen brána H1 (chybí project.json) | B2 funkce 169 ř., G4 bez kontroly WebGL, D4 bez obsluhy ztráty kontextu, D5 bez ořezu dt |
| SlunecniSoustava2026 | křivka pod cílem | dist/ verzovaný (3 147 souborů, 271 MB), engine.js 2 481 ř., 365.25 v 5 a 23.4393 ve 4 souborech, 47 ručních π |
| FireClaudeOpus5.5 | křivka pod cílem | 22 položek v kořeni, datované analýzy v kořeni, 293 (K) ve 4 souborech, cyklus scenarios/index ↔ iter6 ↔ iter7, žádné credits pro 242 assetů |

Před a po: kopie xEngine po samotném `std init` (project.json) splní S2 (křivka 72/79/95 %, průměr 0,87).

Opravené falešné poplachy: „old_“ ve jménu textury z Poly Haven (A2 teď u assetů kontroluje jen složky), obal modulu `createX(){…}` (B2 ho vynechá, když obsahuje 3+ vnitřní funkce), proměnná `leaks` (D2 hledá jen testy s cyklem nebo `renderer.info.memory`), tabulka rezervovaných kláves uvnitř std-core.js (E2 vynechává soubory, které registr definují), testy pojmenované `test_*.py`.

## Kalibrace 2: první dva proutky (2026-12-05, verze 1.1)

| Repo | Před | Po | Co se změnilo |
|---|---|---|---|
| FireLab | křivka 39/47/68 % (S2 ne) | 67/74/82 % (S2 ano, 0,77) | project.json, deník, CREDITS, CHANGELOG, datovaná hlášení do docs/, cyklus importů → rows.js (39 scénářů, test:ui, test:physics zelené). Větev `standardy`. |
| xEngine | brána H1 | 77/85/95 % (S2 ano, 0,90) | jen project.json a .std/ (`--minimal`); nálezy G4, D4, C3, D2 jako návrh N-301 pro vlastníky. Větev `standardy`. |

Falešné poplachy, které odhalilo čtení kódu: D5 ×2 (ořez dt přes `raw` a `maxFrame`), E3 (`?diag`), B5 (hlavička s ukázkou), A4 (`node_modules` v kořeni), I2 (licence jen v manifestu). Každý má případ v samotestu.

Poznatky: (1) heuristika bez ověření v kódu by v těchto dvou repech vedla ke zbytečným změnám; (2) S2 jde u dobře vedeného repa splnit samotnou hygienou (manifest, deník, credits); kódový dluh zůstává v TODO, a to je v pořádku, pokud ho ráčna drží a nepřibývá; (3) repa se souběžnými sešnami potřebují `merge=union` pro deník a návrhy místo přímých změn.

ESLint (verze 1.1): jen vestavěná pravidla, aby nebyly potřeba pluginy. Složitost nad 20 (výchozí mez ESLintu) na 1 000 řádků: FireLab 2,14, xEngine 1,67, SlunecniSoustava 1,28 → cíl 1, mez 4. Délky funkcí ze stromu jsou kratší než z textu (bez prázdných řádků a komentářů); obaly modulů se vynechávají i u víceřádkových podpisů.

## Kalibrace 3: první projektová sešna (Screenshoter, 2026-12-05, verze 1.2)

Souběžná sešna Screenshoter proutek provedla sama podle SKILL.md (S2 91/94/97 %), nástroj neměnila a zapsala 7 podnětů. Hlavní sešna je zpracovala: typ projektu (knihovna), 4 falešné poplachy (G4, D4 přes demo/, D5, H5), 1 chyba nástroje (attest --key) a 1 pravidlo (warn × bug). Kopie Screenshoteru s typem `library` bez výjimek: S2 0,93, zbývá jen oprávněná výjimka B1. FireLab, xEngine a SlunecniSoustava beze změny výsledku. Model „projektová sešna píše podněty, hlavní sešna ladí nástroj“ funguje.

## Hloubka a délka cesty (verze 1.3, 2026-12-06)

Standard pro hloubku repa neexistuje. Tvrdá mez je délka cesty ve Windows (MAX_PATH 260 znaků; Průzkumník ji nepřekročí ani
se zapnutými dlouhými cestami, Git for Windows má `core.longpaths` ve výchozím stavu vypnuté). Místo klonu nebo zipu si
vezme 50–70 znaků, proto mez 180 pro cestu uvnitř repa. Hloubka je náklad na čitelnost: u kódu (čte ho člověk a AI) přísně,
u dat generovaných programem volněji. Přenosná jména podle sady znaků POSIX. Všechna auditovaná repa mají kód nejvýš ve 3
úrovních a cesty do 69 znaků; dřívější jednotná mez 5/8 byla pro kód volná a pro dlaždice a LOD zbytečně přísná.

## Kalibrace 4: řada Boy (Python + Qt, C#; verze 1.4, 2026-12-25)

Proč: PDF-boy měl podle 1.3 splněno 25 z 25 počítaných standardů, a z devíti zkoušek na ztrátu dat v něm téže noci sedm neprošlo.
Kontroly kódu četly skoro jen JavaScript a na ztrátu dat se neptaly.

| Repo | Etapa, typ | Podíl na 100 / ≥ 75 / ≥ 50 % | Průměr | Nejslabší místa podle 1.4 |
|---|---|---|---|---|
| PicsViewer 1.4.0 | S2 desktop | 80 / 98 / 98 | 0,95 | D6 bez zkoušek, start se neměří |
| PDF-boy 0.12.0 | S2 desktop | 79 / 88 / 95 | 0,92 | D6, 20 spolknutých chyb, `json.load` mimo try, funkce o 134 řádcích |
| OCR-boy 0.8.0 | S1 desktop | 92 / 100 / 100 | 0,99 | start se neměří, `cv2.imwrite` bez kontroly |
| Paint-Boy 0.9.1 | S2 desktop | 80 / 88 / 90 | 0,89 | D6, metoda o 239 řádcích, 29 prázdných catch |
| Boy-UseCases | S1 tool | 92 / 92 / 100 | 0,96 | — |
| Voxelizer 0.10.0 | S2 app | 69 / 69 / 82 | 0,79 | 8,3 % řádků nad 160 znaků, 20 spolknutých chyb |
| STANDARDS | S2 tool | 94 / 97 / 100 | 0,98 | složitost lexeru JS |

Žádnému repu změna nesebrala splněnou etapu a ráčna proti základnám 1.3 nehlásí v žádném ze sedmi regresi.

Falešné poplachy odhalené čtením kódu (každý má případ v samotestu nebo opravu): `export const A = 1, B = 2` a data přes zavaděč
(47 hlášení ve Voxelizeru), `import()` uvnitř `page.evaluate`, volitelný import v `try`, abstraktní `NotImplementedError`,
výchozí hodnota parametru a interpolace v C#, knihovna zmíněná jen v dokumentaci.

Meze: K1 brána už od jedné vymyšlené závislosti, protože ve všech sedmi repech je jich nula. K3 cíl 0,2 a mez 3 na 1000 řádků
(naměřeno 0 až 2,4). B1 dlouhé řádky cíl 1 %, mez 10 % (naměřeno 0 až 8,3 %). D6 je brána až od S3: dopsat zkoušky trvá.

Limit: D6 pozná, že zkouška existuje, ne že zkouší to pravé. Proto u brány S2 kontrolor s čistým kontextem.

## Předchůdci (podobné nápady jinde)

- **Fitness functions** (Ford, Parsons, Kua: Building Evolutionary Architectures, 2017): automatické architektonické zábrany. Přesně „měkké standardy s ostrými čísly“.
- **Ratchet / Betterer**: postupné zlepšování, které nesmí couvnout. Odtud `accept` a `check --ratchet`.
- **SonarQube „Clean as You Code“, quality gates**: nový kód musí splnit standard, starý dluh se splácí postupně.
- **git-sizer** (GitHub): metriky velikosti a tvaru repa.
- **ADR** (Michael Nygard, 2011): záznamy rozhodnutí; tady `dec`.
- **The Twelve-Factor App** (2011): konfigurace oddělená od kódu.
- **RRDtool, retence v Graphite/Prometheus**: starší data ve hrubším rozlišení. To je tvůj čtyřúrovňový log; tady jako pohledy místo mazání.
- **MemGPT (2023), Generative Agents (2023), Reflexion (2023)**: vrstvená paměť agentů, váha vzpomínky podle důležitosti a čerstvosti, učení z neúspěchů. Odtud vážení a vyhasínání ve výtahu.
- **Voyager (2023)**: knihovna dovedností, která roste z úspěchů. Odtud lekce → globální výtah → nová pravidla skillu.
- **REUSE / SPDX**: strojově čitelné licence; tady `credits.json`.
- **Performance budgets** (Lighthouse, size-limit): rozpočty výstupu a snímku.
- **AGENTS.md / CLAUDE.md**: pravidla repa pro AI agenty.

## Repo

Ondřej založil jedno repo `OndrejKaplan-DRM/STANDARDS` (2026-12-05). Kořen repa = kořen skillu; globální deník je ve složce `denik/`. Jedno repo místo dvou (skill + deník) je jednodušší na připojení v každé sešně; cena je, že commity deníku a skillu jsou v jedné historii. Verze skillu se proto čte z `standards.json`, ne z gitu.

## Změny skillu

- 1.4.0 (2026-12-25): kategorie K, Python a C#, typ desktop, D6 bezpečí dat, F6 start, ráčna mezi verzemi, `std share`.
- 1.0.0 (2026-12-05): první verze, 50 standardů, std.py, std-core.js, std-shell.js, deník, kalibrace na 3 repech.
- 1.3.0 (2026-12-06): hloubka kódu a dat zvlášť, délka cesty (brána A5), přenosná jména.
- 1.2.0 (2026-12-05): typ projektu, podněty Screenshoteru (attest --key, G4, D4, D5, H5).
- 1.1.0 (2026-12-05): ESLint, --minimal, merge=union, #dev, 6 opravených falešných poplachů, anglické README, MIT.
