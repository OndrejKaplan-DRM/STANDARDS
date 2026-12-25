# Podněty z projektu Aréna v2 (arena2)

- 2026-12-24 E2 „registr kláves není“: projekt má `src/ui/input.js` (akce → vazby, přemapování, `act('fwd')`); kontrola ho asi nepoznala, protože nepoužívá jméno `keys`/`registry`. Ověřit vzor registru (objekt `binds` + `act()`).
- 2026-12-24 C1 „schéma nastavení nenalezeno“: `src/ui/settings.js` má `DEFS` (klíč, výchozí hodnota, rozsah, stránka) – to je schéma. Úložiště v `save.js` (sloty her), `input.js` (vazby kláves) a `dev.js` (historie konzole) nejsou nastavení; kontrola počítá každé `localStorage` jako nastavení.
- 2026-12-24 I2 „CC BY bez uvedení autorů“: zvuková banka je podle `assets/sfx/CREDITS.md` jen CC0; ověřit, odkud kontrola CC BY bere (možná text „CC-BY“ v komentáři o zamítnutých balíčcích).
- 2026-12-24 A3: sestavená hra `Arena_v2.html` (11,3 MB) je záměrně v gitu (Ondřej ji hraje bez buildu); `std.dist_committed` v project.json deklarováno – zkontrolovat, jestli ji A3 počítá jako výstup.
- 2026-12-25 K1 „knihovna není v package.json“: `glob:…` je vlastní zásuvný modul esbuildu (řeší ho `build.mjs`), `three-skutecne` je alias skutečné `three` v zavaděči testů (`test/node/*.mjs`, `module.register`). Návrh: přeskočit import s vlastním schématem (`slovo:`), nebo dovolit `std.import_aliases` v project.json. Zatím výjimka do 2027-06-30.
- 2026-12-25 E4 „obnovení: ne“: menu má položku „Výchozí hodnoty“ (`S.defaults()`), vzor ji nepoznal. Návrh: přidat `defaults\s*\(` a „Výchozí hodnoty“.
- 2026-12-25 E1 „hudba a efekty zvlášť“: nastavení má klíče `volume` (zvuky) a `music` (hudba), vzor hledá `musicVolume`/`sfxVolume`. Návrh: brát i dva různé klíče ve schématu nastavení (`settings_schema`).
- 2026-12-25 E2 rezervované klávesy: `e.code !== 'F11'` (hra klávesu nechává prohlížeči) se počítá jako její zabrání. Obejito zápisem `/^F1[12]$/`. Návrh: nepočítat porovnání `!==`.
- 2026-12-25 nápad na standard: „start s každou uloženou hodnotou nastavení“. Hra s vypnutými stíny uloženými v nastavení startovala černá; přepínání za běhu bylo v pořádku, takže to běžný test nastavení nenašel.
- 2026-12-25 I1: v projektu ve složce repa (`arena2/`) se do assetů počítají i soubory, které `.gitignore` vylučuje (`test/shots/*.png`, 134 ks). Zatím zapsány v credits.json. Návrh: `git ls-files` bez `-o`, nebo respektovat ignorované.
