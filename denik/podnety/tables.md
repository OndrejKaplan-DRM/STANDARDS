# Podněty z projektu Tables

Tabulkový editor pro Windows: Electron, čistý JavaScript, esbuild, electron-builder. První projekt typu `desktop` v JavaScriptu.

- 2027-01-02 · **typ `desktop` čte jen Python a C#.** D3 (ukončení), E1 (panel), E3 (vývojářský režim) a E4 (nastavení) vyšly u Electronu na nule, i když
  aplikace vše má: zavření hlídá `electron/main.cjs` (`win.on('close')`), nastavení má schéma a tlačítko pro výchozí hodnoty, přepínače `--kontrola`
  a `--prevod` jdou přes `process.argv`. Obešla jsem čtyřmi výjimkami do 2027-06-30. Návrh: `chk_desktop.py` ať u závislosti `electron`
  v `package.json` hledá tytéž věci ve `.cjs`/`.mjs`/`.js`.
- 2027-01-02 · **A2 bere `ops-copy.js` jako kopii souboru.** Je to modul s operací kopírování. Návrh: `copy` v názvu hlásit jen tehdy, když vedle leží soubor
  stejného jména bez přípony navíc (`ops.js` + `ops-copy.js` je ale i tady), nebo když se obsah z velké části shoduje.
- 2027-01-02 · **A1 bere `build/` jako výstup** (stejně jako u PDF-boy): electron-builder má `build/` jako výchozí složku pro ikony. Přejmenováno na `resources/`.
- 2027-01-02 · **rozpočet startu chyběl, dokud si uživatel nestěžoval.** Verze 1.0.0 prošla 1000 zkouškami a startovala několik sekund, protože se přenosné
  `.exe` pokaždé rozbalovalo. Návrh pro typ `desktop`: bez `budgets.start_ms` v `project.json` a atestace z hotového programu je F2 nejvýš 0,5.
- 2027-01-02 · **sada zkoušek rozdělená na části potřebuje pevné pořadí.** Test, který padal jen v jedné čtvrtině a sám prošel, vypadal dvakrát na zátěž.
  Návrh do popisu G1: zapisovat i číslo části a pořadí, aby šel pád pustit znovu stejně.
