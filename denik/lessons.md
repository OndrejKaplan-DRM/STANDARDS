# Lekce přes projekty

Max 40 řádků. Formát: `- [rozsah] pravidlo. (důkaz, datum)`. Lekce bez důkazu sem nepatří.

- [webové aplikace s fyzikou a astronomií] Fyzikální a astronomické konstanty se opisují do více modulů (365.25 v 5 souborech, 23.4393 ve 4, 293 K ve 4); hned na začátku založit `constants.js`. (audit C2: SlunecniSoustava2026, FireClaudeOpus5.5, 2026-12-05)
- [repa vedená s AI] Datované analýzy a hlášení končí v kořeni repa (22 položek v kořeni FireLab); zprávy patří do `docs/`, kořen jen README, CLAUDE.md, TODO.md, CHANGELOG, LICENSE. (audit A4: FireClaudeOpus5.5, 2026-12-05)
- [projekty publikované přes GitHub Pages] Verzovaný `dist/` roste rychle (3 147 souborů, 271 MB) a zdvojuje historii; nasazovat z větve nebo releasu, nebo to v project.json deklarovat. (audit A1, F4: SlunecniSoustava2026, 2026-12-05)
- [hry ve WebGL] Kontrola WebGL při startu chyběla ve 2 ze 3 auditovaných rep, obsluha ztráty kontextu v 1; obojí dávat do kostry projektu od S1 (`checkCapabilities`, `webglcontextlost`). (audit G4: xEngine, SlunecniSoustava2026; D4: xEngine; 2026-12-05)
