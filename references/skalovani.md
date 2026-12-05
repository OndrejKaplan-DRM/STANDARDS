# Výkon a škálování (standardy F1–F5, tvůj bod 8)

## Dva referenční stroje

| Profil | Stroj | Cíl |
|---|---|---|
| low | Lenovo T460: Core i5/i7 6. generace (2 jádra / 4 vlákna), Intel HD 520 (sdílená paměť), 8 GB RAM, SSD 256 GB | 30 fps stabilně, p95 snímku ≤ 33 ms |
| high | herní PC do 35 000 Kč, 8 GB VRAM (rozhodnutí xEngine 2026-11-24) | 60 fps při vyšších detailech |

Slabý stroj je **měřítko**, silný dostává víc detailu ze stejných dat. Data nesou kvalitu pro silný stroj; slabý z nich bere méně (LOD, menší textury, kratší dohled).

## Rozpočty (výchozí, uprav v project.json budgets)

Odhady pro HD 520 a Three.js s WebGL 2; ber je jako start a nahraď vlastním měřením (jistota 3/5):

| Metrika | low | high |
|---|---|---|
| Volání kreslení | ≤ 300 | ≤ 1 500 |
| Trojúhelníky ve snímku | ≤ 500 tisíc | ≤ 3 miliony |
| Textury v paměti | ≤ 256 MB | ≤ 2 GB |
| Pixel ratio | 1,0 | do 2,0 |
| Stíny | jedno světlo, mapa 1 024 | víc světel, 2 048–4 096 |
| Vstupní HTML/JS (F4) | ≤ 10 MB | — |
| Celý výstup (F4) | ≤ 100 MB, ≤ 500 souborů | — |

## Měření

- **Výkon se ve sandboxu neměří.** Swiftshader (softwarové WebGL) běží 1–5 fps a nic neříká o HD 520. Ze sandboxu jsou použitelné jen počty: `renderer.info.render.calls`, `.triangles`, `renderer.info.memory`.
- Na T460: režim `?bench` nebo dev panel → p95 času snímku za 30 s typické scény. Výsledek: `std.py attest F2 <ms> --note "T460, Chrome 131, scéna X"`. Atestace platí 90 dní.
- Počty z testu: `std.py attest F3 280 --key draw_calls_low` a `--key tris_low_k 420`.

## Detekce profilu

`detectProfile()` ve `std-core.js`: řetězec GPU (`WEBGL_debug_renderer_info`), `navigator.deviceMemory`, počet jader. Intel HD/UHD, Mali, softwarové vykreslování → low; GeForce, RTX, Radeon RX → high; jinak mid. **Ruční volba v nastavení má vždy přednost** (detekce se plete a Firefox řetězec GPU zaokrouhluje).

## Adaptivní kvalita (F5)

Klouzavý průměr času snímku za 2 s; nad rozpočtem sniž pixel ratio o 0,1 (min 0,6), pod 70 % rozpočtu zvyš. Hystereze 2 s, ať obraz nepumpuje. Počty entit, dohled a hustota vegetace jsou položky profilu, ne literály.

## Otevřené dveře

- Formát dat s místem pro vyšší detail (LOD úrovně, textury 2k/4k vedle 512).
- Žádné meze zadrátované v kódu (antipattern 21).
- Moduly vykreslení oddělené od simulace: simulace jde přepnout na Worker nebo zrychlit nezávisle na grafice.
- WebGPU až jako volitelná cesta; WebGL 2 zůstává základ, dokud ho T460 potřebuje.
