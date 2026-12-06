# Changelog

Formát podle Keep a Changelog, verze podle SemVer. Verze skillu = `version` v `standards.json`.

## [1.3.0] – 2026-12-06

Ondřejova otázka „je 12 úrovní moc a na čem to záleží“.

### Změněno
- A4: hloubka se měří zvlášť pro kód (cíl 4, mez 6) a pro data (cíl 8, mez 12) místo jednoho čísla 5/8 pro všechno.
- A4: nová metrika nepřenosných jmen (mezery, diakritika, znaky mimo `A–Z a–z 0–9 . _ -`; cíl 0, mez 25).
- A5 (brána od S2): nová metrika délky cesty uvnitř repa (cíl 120, mez 180 znaků) kvůli limitu 260 znaků ve Windows
  včetně místa klonu nebo rozbaleného zipu; měří se i výstup `dist/`.
- Kalibrace: FireLab, xEngine, SlunecniSoustava2026, Screenshoter a STANDARDS beze změny verdiktu (kód ≤ 3 úrovně,
  nejdelší cesta 69 znaků).

## [1.2.0] – 2026-12-05

Podněty první projektové sešny (Screenshoter, `denik/podnety/screenshoter.md`).

### Přidáno
- Typ projektu `std.type: app | library | tool` (`std init --type`): standardy, které se typu netýkají, jsou „netýká se“ místo výjimek. U knihovny a nástroje se `demo/` a `examples/` nepočítají do běhového kódu. Screenshoter: 11 výjimek → 1.
- SKILL.md: chyba cizího nástroje nebo skillu → `std log warn`, ne `bug`.

### Opraveno
- `std attest <ID> <hodnota> --key <metrika>` u standardu s jednou metrikou shodil `std check` (TypeError); atestace se teď čte jednotně (`attest_values`).
- G4 a F5 berou jako vykreslovací aplikaci jen WebGL, ne každé `getContext` (2D plátno snímku není hra).
- D5 hlásí zvuk ve skryté kartě jen u trvalého zvuku (hudba, smyčka, ambient), ne u jednorázového pípnutí.
- H5 pozná strukturu i v oddílu „Soubory“ / „Files“ / „Layout“.

## [1.1.0] – 2026-12-05

Ladění po prvních dvou proutcích (FireLab, xEngine) a Ondřejovo „ano“ k ESLintu a anglickému README.

### Přidáno
- `--eslint` (`scripts/eslint_bridge.py`): délky funkcí, složitost na 1 000 řádků, nepoužité symboly, eval (i `setTimeout('kód')`), console — jen vestavěná pravidla, konfigurace v dočasné složce, nic se nezapisuje do repa. Kalibrace složitosti: FireLab 2,1, xEngine 1,7 funkcí nad 20 na 1 000 ř.
- Metriky B2 `complex_per_kloc` a B5 `unused_symbols` (počítají se jen s `--eslint`).
- `std init --minimal` (jen `project.json` a `.std/`); `.std/.gitignore` a `.std/.gitattributes` (`journal.jsonl merge=union` pro souběžné sešny, ověřeno sloučením dvou větví).
- `std.changelog` v `project.json` (adopce vlastního záznamu verzí).
- `urlFlags()` ve std-core: `?dev=1` i `#dev` (artefakt pouští jen hash); panel to používá.
- `README.en.md`, licence MIT, stálá pravidla pro deníky a nová repa.

### Opraveno (falešné poplachy z reálných rep)
- D5: ořez dt přes jinak pojmenovanou proměnnou (`dt = Math.min(raw, 0.1)`, `Math.min(…, maxFrame)`, strop kroků); visibilitychange se vyžaduje jen u zvuku (requestAnimationFrame se ve skryté kartě zastaví sám).
- E3: `?diag=1` / `q.diag === '1'` je dev režim.
- B5: hlavička souboru s ukázkou použití není zakomentovaný kód.
- A4: kořen repa bez `node_modules` a teček; počítají se i nové nepřidané soubory.
- I2: licence uvedená jen v `package.json` je půl problému, ne chybějící licence.
- G1: `tools/test-*.mjs` je test. Hláška `init` vypisuje jen skutečně chybějící pole.
- Ráčna nesrovnává odhad z textu s ESLintem (`≠` v trendu).

## [1.0.0] – 2026-12-05

### Přidáno
- Katalog 50 standardů v 10 kategoriích, etapy S0–S3, křivky, brány, měkké a tvrdé meze.
- `scripts/std.py`: check, accept (ráčna), init, list, map, stats, log, session, digest, waive, attest.
- HTML report na jednu stránku a krátký textový výstup.
- `templates/std-core.js` a `std-shell.js`: nastavení se schématem a migrací, registr kláves s kolizemi, disposer, smyčka s ořezem dt, detekce profilu, kontrola při startu, ovládací panel, test cyklu.
- Deník s výtahy L1–L3 a podmíněnými neúspěchy (`revisit`).
- Reference: deník, 42 antipatternů, konfigurace, životní cyklus, licence, škálování, zdůvodnění.
- Samotesty: 35 kontrol nástroje, 18 kontrol panelu v Chromiu.
- Kalibrace na repech xEngine, SlunecniSoustava2026 a FireClaudeOpus5.5.
