# Podněty z projektu Voxelizer

## 2026-12-14 · voxelizer · F3 · chybějící kontrola
- Co audit řekl: F3 bere „volání kreslení na profilu low“ z atestace; v testu se přirozeně čte `renderer.info.render.calls` nebo počet volání vlastního rendereru.
- Co je v kódu: `src/render/terrain.js:317` kreslí terén jedním `multiDrawElementsWEBGL` za průchod (3 volání), ale s 400–620 rozsahy (`stats.draws`). ANGLE na D3D11 (Chrome ve Windows, cílový T460) multi-draw nativně nemá a rozepíše ho na samostatná kreslení s aktualizací `gl_DrawID`.
- Návrh: u F3 rozlišit `calls` (volání API) a `ranges` (dílčí kreslení v multi-draw / instancích), rozpočet počítat z `ranges` a v `fix` zmínit, že multi-draw šetří JS a validaci, ne ovladač. Voxelizer atestoval konzervativně 630 (rozsahy + Three.js).
- Stav: otevřený

## 2026-12-14 · voxelizer · lessons.md · nápad
- Co je v souboru: hlavička `denik/lessons.md` říká „Max 40 řádků“, souboru je 82 lekcí. Projektová sešna proto nové lekce nepřidala a navrhuje je sem; sloučení a výběr patří hlavní sešně.
- Návrhy lekcí (ověřené, s důkazem):
  - [three.js + vlastní kód WebGL] `renderer.resetState()` vynuluje i aktuální cíl kreslení Three.js → po vlastním průchodu znovu `setRenderTarget(cíl)`; Three.js nechává `UNPACK_FLIP_Y` (a jiné pixelStorei) z posledního nahrání textury → před vlastním `texSubImage2D` vrátit výchozí stav. (Voxelizer 0.8.0, `test/t11_kontext.mjs`: bez oprav obloha v cestě přes cíl 0,0,0 a rozdíl terénu 68 proti šumu 0; 2026-12-14)
  - [benchmark spouštěný z menu] Benchmark musí sám ověřit, že měří zamýšlenou scénu (režim, běžící simulace, panel s výsledkem): s předehřátým světem v pozadí měřil Voxelizer Dílnu, otevřený panel pozastavil požár a výsledek byl falešné „✅ 120 FPS“. (`test/t12_bench.mjs` na starém kódu padá; 2026-12-14)
  - [pronásledování s omezeným otáčením: zvířata, NPC] Poloměr zatáčky v/ω větší než dosah útoku = cíl se jen obíhá; zblízka zpomalit nebo zrychlit otáčení. (Voxelizer t7 padal ve 2 z 5 běhů, po opravě 48 z 48 pokusů; 2026-12-14)
  - [vytažení bloku do metody] Před během testů projít volné proměnné bloku: `dt` z rodičovské funkce dal ReferenceError jen při kopání v sandboxu; chytila to až celá regrese (t1, t5, t6, t8), ne cílené testy. (2026-12-14)
- Stav: otevřený

## 2026-12-15 · voxelizer · std log · drobnost
- Co se stalo: `std.py log bug "…" --res "<text opravy>"` spadl s tracebackem `ValueError: neznámý výsledek …` (scripts/journal.py:128). Povolené hodnoty (`ok, fail, mixed, open, dead`, journal.py:18) chybová hláška nevypíše a `--help` u `--res` taky ne.
- Návrh: v `log --help` u `--res` uvést `{ok,fail,mixed,open,dead}` (argparse `choices`), chybu vypsat jedním řádkem bez tracebacku. Text opravy patří do `what` nebo `--why`.
- Stav: otevřený

## 2026-12-15 · voxelizer · lessons.md · nápad
- Návrhy lekcí (ověřené, s důkazem; hlavní sešna rozhodne o sloučení):
  - [streamovaný LOD s oktalovým stromem] Po každém novém výběru uzlů přepočítat seznam kreslení hned, ne až s periodou: zahozené chunky bez GPU dělaly ve Voxelizeru až 200 ms díry; při zhrubnutí držet jemné potomky, dokud hrubý rodič není hotový. Důkaz: test t19 (snímek hned po oddálení) před a po opravě, `src/world/lodstream.js`.
  - [Web Worker v sandboxovaném náhledu] Když blob: workery zakáže CSP náhledu, kód workeru jde spustit z `data:text/javascript;base64,…`; o použitelnosti rozhodnout ping/pong s časovým limitem, ne jen výjimkou konstruktoru. Důkaz: Voxelizer t13 (varianty blob zakázán / žádné workery / mlčící workery).
  - [procedurální zvuk] Hlasy jako čisté funkce `fn(ctx, out, t, v, R)` dovolí stejný kód testovat v Node přes `node-web-audio-api` (OfflineAudioContext): NaN, ořez, dominantní kmitočet v pásmu druhu. Důkaz: Voxelizer t18 (15 hlasů × 2 semínka).
- Stav: otevřený

## 2026-12-24 · voxelizer · std log / G3 · drobnost
- Co se stalo: G3 počítá chybu jako hlídanou testem, když `ref` nebo `test` obsahuje „test“ (`scripts/chk_app.py`), ale `std log` volbu `--test` nemá. Opravu dodatečného odkazu jsem dělala úpravou řádku v `.std/journal.jsonl` (2026-12-18, chyba „zvířata kroužila u schodů hrubého LOD“), jak radí SKILL.md.
- Návrh: `std log bug … --test test/t7.mjs` (zapíše pole `test`), a v nápovědě u `bug` jedna věta „bez --ref/--test na test shodí G3“.
- Stav: otevřený

## 2026-12-24 · voxelizer · B / C · chybějící kontrola
- Co je v kódu: doháněcí pohyb a časovače po snímcích, ne podle `dt`: `src/game/hunt_leaders.js:212` `b.t += 1 / 60` (bublina hesla při 20 snímcích/s visí 3× déle). Lekce Soustavy 200 z 2026-12-24 popisuje stejnou chybu (`x += (cíl − x) · k`).
- Návrh: heuristika „čas po snímcích“: přičtení konstanty `1 / 60`, `1/30`, `0.016` k proměnné času, a `+= (a − b) * k` bez `dt` v témže výrazu; výjimka pro fixní krok simulace (proměnná `FIXED_DT`).
- Stav: otevřený

## 2026-12-24 · voxelizer · A · chybějící kontrola
- Co je v kódu: velmi dlouhé řádky – nad 160 znaků má `src/game/hunt.js` 35 řádků, `hunt_arena.js` 25 (nejdelší 693 znaků), `hunt_leaders.js` 34, `animals.js` 60, `worldmode.js` 40. B1/B2 měří řádky souborů a funkcí, takže hustý kód vychází lépe než čitelný; AI čtenář přitom výpisy ořezává.
- Návrh: metrika „podíl řádků nad 160 znaků“ (měkká mez 1 %, tvrdá 5 %) u kódu mimo `dist/` a vygenerované soubory; počítat ji i v B2 jako znaky/80 místo řádků.
- Stav: otevřený
