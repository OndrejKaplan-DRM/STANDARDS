# Hodnoty, konstanty a nastavení (standardy C1–C4)

Tvůj bod 9 má správné jádro: hodnoty mají třídy podle toho, **kdo je smí měnit a kdy**. Chyběly třídy, pořadí priorit a hraniční případy.

## Sedm tříd hodnot

| Třída | Kdo mění | Kde žije | Příklad | Chyba, když je jinde |
|---|---|---|---|---|
| 1 Matematika a fyzika | nikdo | jazyk nebo jeden modul `constants.js` | `Math.PI`, g = 9,81 m/s², 365,25 dne | vlastní π, 9.81 v pěti souborech |
| 2 Formát a protokol | jen s migrací | modul formátu + číslo verze | verze uložené hry, pole xSpace | starý save shodí start |
| 3 Build | build | `project.json`, `define` v esbuild | verze, commit, příznak dev | ručně psaná verze v O aplikaci |
| 4 Prostředí (zjištěné) | stroj | za běhu, nikdy uložené natvrdo | `devicePixelRatio`, rozlišení, profil GPU | 1920 × 1080 v kódu |
| 5 Ladění návrháře | ty | datové soubory, tabulky (JSON) | poškození zbraní, hustota trávy | balanc rozházený po logice |
| 6 Uživatelské nastavení | uživatel | schéma nastavení | hlasitost, citlivost myši, kvalita | localStorage klíče na 7 místech |
| 7 Obsah | data | soubory úrovní a assetů | levely, prefaby | geometrie levelu v JS |

Rozlišení obrazovky z tvého příkladu je tedy dvě hodnoty: zjištěné rozlišení (třída 4) a zvolené měřítko vykreslení (třída 6, výchozí hodnotu odvodí profil).

## Pořadí priorit (od nejslabší)

`výchozí ze schématu < profil stroje < uložené uživatelem < URL ?set.klic=… (jen v dev režimu nebo u klíčů url:true)`

Jedna funkce to skládá (`createSettings` ve `std-core.js`). Nikdo jiný nečte `localStorage` přímo.

## Schéma: povinné údaje

`type`, `default`, `min`/`max` nebo `options`, `label`, `unit` (když má jednotku), `group`, `scope` (`user`, `device`, `dev`), `restart` (projeví se až po restartu). Jednotka patří i do jména proměnné v kódu: `fovDeg`, `durationMs`, `speedMps`.

## Hraniční případy (to, co amatérský návrh přehlédne)

1. **Stará uložená data po změně verze** → `version` + `migrate(old, fromVersion)`; neznámé klíče zahodit, chybějící doplnit výchozí.
2. **Poškozená nebo podvržená data** (ruční úprava, plný disk) → `try/catch` kolem `JSON.parse`, ořez na rozsah, `NaN` → výchozí. Ověřeno testem `test_shell.cjs`.
3. **Úložiště nedostupné** (artefakt claude.ai, soukromé okno) → běh jen v paměti a hláška „nastavení se neuloží“. Pozor: výjimku hází už **čtení** `globalThis.localStorage`, ne jen `setItem`.
4. **Hodnota per zařízení vs. per uživatel**: kvalita grafiky patří k zařízení (`scope: device`), citlivost myši k člověku. Při synchronizaci mezi stroji se `device` nepřenáší.
5. **Odvozené hodnoty se neukládají**: ukládá se kvalita „nízká“, ne 14 parametrů, které z ní plynou. Jinak změna profilu v nové verzi nemá vliv.
6. **Stupně a radiány, sekundy a milisekundy**: jednotka ve jménu, převod jen na hranici (UI ↔ simulace).
7. **Příliš velká centralizace je taky chyba.** Jeden 2 000řádkový `config.js` se vším je božský objekt. Pravidlo: pojmenovaná konstanta žije **v nejužším modulu, který pokrývá všechna její použití**. Do schématu jdou jen třídy 6 (uživatel) a výběr z třídy 5, který chceš ladit z panelu.
8. **Magická čísla, která jsou v pořádku**: 0, 1, −1, 2, 0,5, indexy, mocniny dvou u textur, 255 u barev. Kontrola C2 proto hledá jen čísla s 3+ platnými číslicemi opakovaná ve 2+ souborech (9,81; 23,4393; 293 K): u nich je skoro jisté, že jde o stejnou konstantu.
9. **Otevřené meze**: počet entit, dohled, rozlišení stínů jsou nastavení nebo položky profilu, ne literály v cyklech. Tím zůstávají otevřené dveře ke škálování (F5).

## Kolize (tvůj bod 5)

- **Klávesy**: jeden registr (`createKeymap`), kontrola kolizí v rámci kontextu (`hra`, `menu`, `global`) při startu a po přemapování, varování u rezervovaných kláves (Ctrl+W/T/N/Q/Tab/L/R, F5, F11, F12, Alt+F4, Esc při zamčené myši).
- **Jména a globály**: jeden jmenný prostor `window.__app` (C4). Moduly ES místo globálních skriptů.
- **Nastavení**: klíče jen ve schématu; dva moduly nesmí zapisovat stejný klíč (registr v jednom souboru to vynutí sám).
