# Životní cyklus, paměť a ukončení (standardy D1–D5, E1, E3, G4)

## Co znamená „aplikace po sobě zamete RAM“

Doslova to v prohlížeči nejde a ani není potřeba: JavaScript má garbage collector, který si nevynutíš, a zavření karty uvolní všechno. Reálný obsah požadavku je **úklid prostředků, které GC neuvolní nebo které běží dál**:

| Prostředek | Proč ho GC neuvolní | Úklid |
|---|---|---|
| Geometrie, materiály, textury, render targety Three.js | leží v paměti GPU | `.dispose()`; u textur i obrázek |
| Renderer | WebGL kontext (prohlížeč jich povolí jen pár) | `renderer.dispose()`, `renderer.forceContextLoss()` |
| Posluchače událostí | drží odkaz na objekt | `AbortController` (disposer.on) |
| `setInterval`, `requestAnimationFrame` | běží dál | `clearInterval`, `cancelAnimationFrame` |
| AudioContext, zdroje zvuku | systémový zvuk | `ctx.close()`, `source.stop()` |
| Worker | samostatné vlákno | `worker.terminate()` |
| Object URL | blob v paměti | `URL.revokeObjectURL()` |
| Rostoucí pole (stopy, logy, částice) | nikdo je nemaže | strop nebo kruhový buffer |

Nástroj: `createDisposer()` ze `std-core.js`. Všechno, co aplikace vytvoří, projde přes `own()`, `on()`, `interval()` nebo `url()`. Konec volá `disposeAll()` v opačném pořadí.

## Důkaz: test cyklu (D2)

Úklid se neodhaduje, měří se. Aplikace dostane `start()` a `stop()`, panel má v dev režimu **Test cyklu ×5**:

1. `stop()`, změř výchozí stav (`renderer.info.memory.geometries`, `.textures`, počet posluchačů, `disposer.count()`, v Chromu `performance.memory.usedJSHeapSize` jen orientačně).
2. 5× `start()` + `stop()`.
3. Změř znovu. Nárůst > 0 = únik. Výsledek zapiš: `std.py attest D2 <procenta> --note "…"`.

Ověřeno na ukázce: bez úniku 0 %, se záměrným únikem test hlásí nárůst (scripts/test_shell.cjs).

## Ukončení (D3)

`window.close()` funguje jen u okna, které otevřel skript. Tlačítko Konec proto:
1. zastaví smyčku a zvuk, uvolní prostředky (`disposeAll`), ukončí celou obrazovku a zámek myši,
2. ukáže obrazovku „Aplikace je ukončená, uvolněno N prostředků“ s tlačítkem **Spustit znovu**.

V tlustém klientu (Electron, Tauri) pak navíc zavře okno; to je jediný případ, kdy „konec“ ukončí i proces.

## Smyčka (D5)

- `dt = min(dt, 0,1 s)`: po přepnutí karty se fyzika nepropadne zdí.
- `visibilitychange` → pauza; po návratu se `dt` neakumuluje.
- Fyzika na pevném kroku (např. 120 Hz s akumulátorem), vykreslení s proměnným dt.

## Ztráta WebGL kontextu (D4)

Na Intel HD 520 se stává při přetížení paměti nebo po uspání. Obsluha: `webglcontextlost` → `preventDefault()`, pauza, hláška; `webglcontextrestored` → znovu nahrát textury a geometrie (proto je dobré mít assety načitatelné znovu, ne jen jednou při startu).

## Kontrola při startu (G4)

`checkCapabilities()` před vytvořením rendereru: WebGL 2, úložiště, zvuk, celá obrazovka, zámek myši. Problém = čitelná hláška pro člověka místo černé obrazovky. To je smysluplná část tvého bodu 6 „autovalidace stavu aplikace“.

## Ovládací panel (E1, E3, E4)

`mountShell()` ze `std-shell.js`, 256 řádků, bez závislostí a bez `innerHTML`:

| Prvek | Chování |
|---|---|
| ⚙ vpravo nahoře, F10 | otevře panel; aplikace dostane `onPause(true)` |
| Nastavení | generuje se ze schématu, skupiny podle `group`, `scope: dev` jen v dev režimu |
| Zvuk | celková hlasitost, hudba, efekty, ztlumení (`AUDIO_SCHEMA`) |
| Ovládání | tabulka akcí z registru kláves, kolize a rezervované klávesy červeně |
| O aplikaci | z `manifest` (+ `.std/stats.json` vložené buildem): verze, commit, autor, licence, repo, AI, sešny, testy, autoři assetů |
| Vývojář | jen `?dev=1` nebo `__std.dev(true)`: fps a p95, statistiky aplikace, test cyklu, měřič snímků |
| Celá obrazovka, Obnovit výchozí, Pokračovat, Konec | patička |

Proč F10 a ne Esc: Esc si bere prohlížeč (ukončí zámek myši i celou obrazovku) a při zamčené myši událost aplikaci vůbec nedorazí. Panel se proto otevře sám, když aplikace ztratí zámek myši (`pointerlockchange`). Hra může Esc přidat do registru pro stav bez zámku.

Dev režim není zabezpečení. Heslo v konzoli si přečte každý, kdo otevře zdroj. Slouží jen k tomu, aby ladicí nástroje nepřekážely.

## Zapojení do existující hry (postup)

1. Zkopíruj `std-core.js` a `std-shell.js` do `src/std/` (`std.py init --shell`).
2. Schéma: posbírej všechny `localStorage` klíče a nastavení z UI do jednoho `createSettings`.
3. Klávesy: posbírej `e.code ===` z celého kódu do `createKeymap`; spusť `conflicts()`.
4. Disposer: projdi `new THREE.*Geometry|Material|Texture`, `addEventListener`, `setInterval` a obal je.
5. `mountShell({ manifest, settings, keymap, disposer, onPause, onQuit, onRestart, stats, cycle })`.
6. Test cyklu v dev režimu, výsledek do atestace.

Existující panel (např. xShell v xEngine) se nenahrazuje: stačí, když splní stejných pět prvků E1.
