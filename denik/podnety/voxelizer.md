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
