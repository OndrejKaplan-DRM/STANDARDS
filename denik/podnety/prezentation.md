# Podněty – Prezentation (prezentation)

## 2027-01-02 · prezentation · D3, E1, E3, E4 · falešný poplach
- Co audit řekl: typ `desktop` → D3 „okno nemá obsluhu zavření (closeEvent, OnFormClosing)“, E1 „má: nic“, E3 „chybí přepínač --selftest nebo --debug“, E4 „ukládání: ne; obnovení výchozích: ne“.
- Co je v kódu: program je Electron. Zavření `electron/main.cjs` (`w.on('close')` + dotaz v okně), panel `src/ui/dlg/doc.js` (`options`, `about`), samotest `--kontrola soubor.json`, ukládání `setOpt` v `src/ui/app.js` a „Obnovit výchozí“.
- Návrh: `chk_desktop.py` poznat Electron (`electron` v package.json nebo `electron/main.*js`) a hledat `on('close'`, `app.quit`, `getNormalBounds`/`setBounds`, přepínač v `process.argv`, `localStorage`/soubor nastavení, tlačítko s textem „výchozí“. Čtečka JS (`scan.py`) už existuje.
- Stav: otevřený

## 2027-01-02 · prezentation · E4 · užitečný nález
- Kontrola sice JS nečte, ale její otázka odhalila, že okno Možnosti opravdu nemělo návrat k výchozím hodnotám. Kontrolu nerušit, jen naučit číst JS.
- Stav: otevřený

## 2027-01-02 · prezentation · B4 · nápad
- Co audit řekl: 49 modulů v cyklech.
- Co je v kódu: větší část vede přes dynamický `import()` v `src/ui/parts.js` (líné části programu), který cyklus při načtení nedělá.
- Návrh: hrany z `import()` do B4 nepočítat, nebo je vypsat zvlášť.
- Stav: otevřený

## 2027-01-02 · prezentation · C2 · nápad
- Co audit řekl: 9525, 12700, 914400 v desítkách souborů.
- Co je v kódu: převodní konstanty EMU ze standardu Open XML (pixel, bod, palec), stejná čísla jako ve specifikaci.
- Návrh: v projektech s pptx/docx/xlsx je vypsat jako jednu položku „jednotky OOXML“, ne jako tři různá magická čísla.
- Stav: otevřený
