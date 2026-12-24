# Podněty z projektu Povětří (a enginu Střelmistra)

## 2026-12-24 · povetri · A3, B2 · chybějící kontrola
- Co audit řekl: A3 a B2 splněny (největší funkce 83 řádků), pohled S2 „splněna“, průměr 0,77.
- Co je v kódu: 38 souborů, 5 208 řádků, z toho 577 přes 200 znaků a 49 přes 400, nejdelší 1 139 (`src/main.js`). `src/game/game.js` má 374 řádků, ale 37 391 znaků. Na řádku bývá deset i více příkazů; pětkrát tam komentář `//` spolkl kód.
- Návrh: metrika hustoty (podíl řádků nad 160 znaků, středníky na řádek mimo řetězce) a délku souboru i funkce počítat také ve znacích. Patří k plánu 1.4 „pravdivost“: číslo auditu dnes hlavní dluh projektu nevidí.
- Stav: otevřený

## 2026-12-24 · povetri · F5 · falešný poplach
- Co audit řekl: adaptivní kvalita chybí (`adaptive=0`).
- Co je v kódu: `src/main.js:279` `govern(dt)` řídí hloubku ostrosti, rozlišení, dohled (`viewK`) a úsporné stínování podle času snímku; hlídá to zkouška `test/t7_hlidac.cjs`.
- Návrh: rozpoznat i vlastní jména (govern, governor) nebo deklaraci v `project.json` s odkazem na zkoušku.
- Stav: otevřený

## 2026-12-24 · povetri · E4 · falešný poplach (z poloviny)
- Co audit řekl: nastavení se neukládá a nejde vrátit.
- Co je v kódu: ukládá se přes obal `store.set('set', S)` (`src/main.js:65`, zkouška `test/t3_ui.cjs`); tlačítko Obnovit výchozí opravdu chybí.
- Návrh: hledat i obal nad `localStorage` a obě poloviny standardu hlásit zvlášť.
- Stav: otevřený

## 2026-12-24 · povetri · I2 · falešný poplach ze šablony
- Co audit řekl: „CC BY bez uvedení autorů v aplikaci“.
- Co je v kódu: `std init --docs` založil `credits.json` s ukázkovými řádky (Freesound CC-BY-4.0, Quaternius, Poly Haven, three.js) a audit je četl jako díla projektu.
- Návrh: šablona s prázdným `items` a ukázkou v `about`, nebo příznak `"example": true`, který audit přeskočí.
- Stav: otevřený

## 2026-12-24 · povetri · G3 · nápad
- Co audit řekl: 3 ze 4 chyb mají test.
- Co je v kódu: čtvrtou chybu (komentář polykající kód) hlídá kontrola v sestavení `tools/build.mjs`, ne soubor v `test/`.
- Návrh: uznat odkaz na kontrolu v nástroji sestavení, nebo v nápravě doporučit jednotkovou zkoušku té kontroly.
- Stav: otevřený

## 2026-12-24 · povetri · deník · nápad
- Co se stalo: projekt vznikl 2026-12-14 bez `.std/`; 23 záznamů jsem zapsala zpětně 2026-12-24 a všechny nesou dnešní čas (datum události je jen v textu a ve štítku `zpetne`).
- Návrh: `std log --at RRRR-MM-DD[THH:MM]` pro zpětný zápis s příznakem, aby výtah nepočítal trvání sešny z dávky.
- Stav: otevřený
