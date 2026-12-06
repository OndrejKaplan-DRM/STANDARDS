# Podněty ze Screenshoteru

## 2026-12-05 · screenshoter · E1, E3, F1, F2, F3, F5, H2 · nápad
- Co audit řekl: panel aplikace, dev režim, profily kvality, rozpočet snímku a scény, adaptivní kvalita, O aplikaci – vše ○.
- Co je v kódu: Screenshoter je knihovna vkládaná do cizích aplikací, nemá vlastní vykreslovací smyčku ani panel aplikace.
- Návrh: typ projektu v `project.json` (`std.type: "app" | "library" | "tool"`); u `library` tyto standardy „netýká se“.
  Teď 7 výjimek do 2027-06-05 se stejným důvodem.
- Stav: opraveno ve verzi 1.2.0 (`std.type: "library"` v project.json, výjimky E1, E3, F1, F2, F3, F5, H2 smazat)

## 2026-12-05 · screenshoter · G4 · falešný poplach
- Co audit řekl: kontrola při startu chybí (boot_check=0).
- Co je v kódu: `chk_app.py:205` bere jako vykreslovací aplikaci cokoli s `getContext` – tady jen 2D plátna pro snímek (`screenshoter.js`, `composite`, `drawMarker`).
- Návrh: použít `WEBGL_RE` jako D4 (`WebGLRenderer|getContext('webgl…')`).
- Stav: opraveno ve verzi 1.2.0 (výjimku v projektu lze smazat)

## 2026-12-05 · screenshoter · D4 · falešný poplach
- Co audit řekl: chybí obsluha `webglcontextlost`.
- Co je v kódu: WebGL vytváří jen `demo/index.html` (testovací ukázka knihovny), samotná knihovna ne.
- Návrh: `demo/` (a `examples/`) u knihoven nepočítat do `runtime_js`, nebo jen s typem `app`.
- Stav: opraveno ve verzi 1.2.0 (výjimku v projektu lze smazat)

## 2026-12-05 · screenshoter · D5 · falešný poplach
- Co audit řekl: zvuk hraje i ve skryté kartě (chybí `visibilitychange`).
- Co je v kódu: AudioContext jen na pípnutí při stisku uživatele; ve skryté kartě klávesy nechodí; `vypni()` kontext zavře.
- Návrh: hlásit jen u smyčky nebo hudby (`loop`, `<audio loop>`, `AudioBufferSourceNode.loop`), ne u jednorázových tónů.
- Stav: opraveno ve verzi 1.2.0 (výjimku v projektu lze smazat)

## 2026-12-05 · screenshoter · H5 · falešný poplach
- Co audit řekl: README a CLAUDE.md – chybí „struktura“.
- Co je v kódu: `CLAUDE.md` měl oddíl `## Soubory` (seznam souborů s účelem); regex `chk_app.py:270` zná jen struktur|structure|kde co je|map.
- Návrh: přidat `soubory|files|layout`. V projektu obejito přejmenováním nadpisu na „Struktura (soubory)“.
- Stav: opraveno ve verzi 1.2.0

## 2026-12-05 · screenshoter · D2 · chyba nástroje
- Co se stalo: `std attest D2 0 --key cycle_growth_pct …` uloží `{"cycle_growth_pct": 0.0}`; `std check` pak spadne
  (`TypeError: '<=' not supported between dict and int` ve `fulfil`).
- Kde: `ops.py:193` (s `--key` slovník), `chk_code.py:428` (D2 čte `a['value']` jako číslo).
- Návrh: D2 (a všechny jednometrikové kontroly) přes společné čtení atestace jako `chk_app.py:121`, nebo `attest` odmítne `--key`
  u standardu s jednou metrikou. Případ do samotestu.
- Stav: opraveno ve verzi 1.2.0

## 2026-12-05 · screenshoter · G3 · nápad
- Co se stalo: chybu nástroje STANDARDS jsem nejdřív zapsala do deníku projektu jako `bug` → G3 „0/1 chyb má test“.
- Návrh: v SKILL.md §5 věta „chyby cizích nástrojů a skillu → `std log warn`, ne `bug`“.
- Stav: opraveno ve verzi 1.2.0 (SKILL.md §5)

## 2026-12-06 · screenshoter · C1 · nápad
- Co audit řekl: „schéma: nenalezeno“, i když všechny volby a výchozí hodnoty knihovny jsou v jednom objektu `VYCHOZI`.
- Co je v kódu: `chk_code.py:311–313` hledá jen soubor (`std.settings_schema`, název se „settings schema“) nebo
  `SETTINGS_SCHEMA|settingsSchema|SCHEMA = {|createSettings(`. V projektu namapováno `std.settings_schema: "screenshoter.js"`.
- Návrh: `std.settings_schema` ve tvaru `soubor#symbol` (ověřit, že symbol v souboru je), u knihoven brát i objekt výchozích voleb.
- Stav: otevřený

## 2026-12-06 · screenshoter · B1 · nápad
- Co audit řekl: ráčna „B1 0.34 → 0.00“ u standardu s platnou výjimkou (soubor přerostl tvrdou mez 1 500 ř.).
- Co je v kódu: regrese je skutečná (+670 ř. ve 0.3.0); přijata vědomě (`std log dec`), rozdělení je v Otevřené projektu.
- Návrh: ponechat (ráčna má hlídat i výjimky), jen ve výpisu označit „regrese u výjimky“, ať je vidět, že výjimka růst nekryje.
- Stav: otevřený
