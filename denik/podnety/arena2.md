# Podněty z projektu Aréna v2 (arena2)

- 2026-12-24 E2 „registr kláves není“: projekt má `src/ui/input.js` (akce → vazby, přemapování, `act('fwd')`); kontrola ho asi nepoznala, protože nepoužívá jméno `keys`/`registry`. Ověřit vzor registru (objekt `binds` + `act()`).
- 2026-12-24 C1 „schéma nastavení nenalezeno“: `src/ui/settings.js` má `DEFS` (klíč, výchozí hodnota, rozsah, stránka) – to je schéma. Úložiště v `save.js` (sloty her), `input.js` (vazby kláves) a `dev.js` (historie konzole) nejsou nastavení; kontrola počítá každé `localStorage` jako nastavení.
- 2026-12-24 I2 „CC BY bez uvedení autorů“: zvuková banka je podle `assets/sfx/CREDITS.md` jen CC0; ověřit, odkud kontrola CC BY bere (možná text „CC-BY“ v komentáři o zamítnutých balíčcích).
- 2026-12-24 A3: sestavená hra `Arena_v2.html` (11,3 MB) je záměrně v gitu (Ondřej ji hraje bez buildu); `std.dist_committed` v project.json deklarováno – zkontrolovat, jestli ji A3 počítá jako výstup.
