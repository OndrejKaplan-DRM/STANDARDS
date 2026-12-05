# Katalog amatérských chyb a slepých uliček (tvůj bod 10)

Místo „TOP 100“ je tady 42 vzorů, které se v tvých projektech (webové hry v Three.js, jednosouborové buildy, souběžné sešny AI) reálně vyskytují. U každého: jak ho poznat (ID standardu = automaticky, „ručně“ = při revizi), náprava a **kdy je to v pořádku**. Poslední sloupec je tvoje „druhá šance“: nic se nezavrhuje bez kontextu.

Pravidlo druhé šance: postup se označí jako slepá ulička až po **dvou nezávislých pokusech s pochopenou příčinou**. Do té doby je to `fail` s hypotézou a podmínkou `revisit` (references/denik.md).

## Struktura a verze

| # | Antipattern | Pozná | Náprava | V pořádku, když |
|---|---|---|---|---|
| 1 | Verze kopírováním (`hra_v3_final/`, `_old.js`, datum ve jménu) | A2 | git větve a tagy, jedno živé jméno | archiv cizí hry beze změny (skill prevzeti-cizi-hry), datované měření v `docs/` |
| 2 | Úprava sestaveného výstupu místo zdroje | A1, ručně | upravit `src/`, přestavět | nouzová oprava publikované verze, hned převedená do zdroje |
| 3 | Originály binárek v gitu (.blend, wav, 8k PNG) | A3 | originály mimo git nebo LFS, v repu skript a odvozenina | malý originál (< 1 MB), který se mění jen výjimečně |
| 4 | Zprávy a analýzy v kořeni repa | A4 (root_entries) | `docs/` s podsložkami | README, LICENSE, CHANGELOG, CLAUDE.md, TODO.md |
| 5 | Kopírování kódu mezi projekty | A2 (duplikáty), ručně | sdílený modul nebo balík, git submodul | jednorázové převzetí s poznámkou o původu |
| 6 | node_modules nebo build cache v gitu | A5 | .gitignore, lockfile | nikdy |

## Kód

| # | Antipattern | Pozná | Náprava | V pořádku, když |
|---|---|---|---|---|
| 7 | Monolit: celá hra v jednom souboru o tisících řádků | B1 | moduly + esbuild do jednoho HTML | skica S0 na jedno odpoledne |
| 8 | Božský objekt `G` / `game` sdílený všemi | ručně, B4 | registr systémů, explicitní závislosti | malý kontext předávaný parametrem |
| 9 | Funkce na několik obrazovek | B2 | pojmenované kroky | generovaná tabulka dat |
| 10 | Cyklické importy | B4 | třetí modul nebo událost | nikdy |
| 11 | Zakomentovaný kód „pro jistotu“ | B5 | smazat, zapsat do deníku s commitem | krátký příklad použití v dokumentaci |
| 12 | Globální proměnné na `window` | C4 | jeden jmenný prostor `__app` | háček pro testy uvnitř `__app` |
| 13 | Řetězcové názvy událostí s překlepy | ručně | konstanty nebo registr událostí | — |
| 14 | `catch {}` bez reakce | ručně (grep `catch\s*\{\s*\}`) | zalogovat a degradovat srozumitelně | čtení volitelného úložiště (komentář proč) |
| 15 | Neošetřená odmítnutá Promise | ručně, konzole | `.catch`, `unhandledrejection` | — |

## Hodnoty a nastavení

| # | Antipattern | Pozná | Náprava | V pořádku, když |
|---|---|---|---|---|
| 16 | Stejná konstanta opsaná do více souborů | C2 | pojmenovaná konstanta v nejužším společném modulu | dvě náhodně stejná čísla s různým významem (pojmenuj obě) |
| 17 | Vlastní π, ruční převod stupňů | C2 | `Math.PI`, `THREE.MathUtils.degToRad` | — |
| 18 | localStorage rozházený po modulech | C1 | jeden settings modul se schématem | — |
| 19 | Čtení úložiště bez try | C3 | `createSettings` | — |
| 20 | Jednotky jen v hlavě (stupně/radiány, s/ms) | ručně | jednotka ve jménu | — |
| 21 | Zadrátované meze (`for i < 500`) | F5, ručně | nastavení nebo profil | hranice formátu (např. 65 535 indexů) |
| 22 | Ručně psaná verze a datum v O aplikaci | H2 | vložit při buildu | — |

## Smyčka, paměť, GPU

| # | Antipattern | Pozná | Náprava | V pořádku, když |
|---|---|---|---|---|
| 23 | Pohyb bez dt (závislý na fps) | ručně | vše × dt, fyzika na pevném kroku | tahová hra |
| 24 | Neoříznuté dt po přepnutí karty | D5 | `min(dt, 0,1)` | — |
| 25 | `setInterval` jako herní smyčka | ručně | `requestAnimationFrame` | tik serveru, autosave |
| 26 | `new Vector3()` v každém snímku | ručně (profil GC) | předalokované dočasné objekty | mimo smyčku |
| 27 | Geometrie/materiál/textura bez dispose | D1, D2 | disposer, test cyklu | aplikace, která nikdy nemění scénu |
| 28 | Posluchače přidané znovu při každém restartu | D2 | `AbortController`, disposer.on | — |
| 29 | Neomezeně rostoucí pole (stopy, log, trosky) | ručně | strop, kruhový buffer, pooly | — |
| 30 | Částice bez poolu | ručně | pool / InstancedMesh | do pár desítek kusů |
| 31 | Kompilace shaderů za běhu (záškuby) | ručně | `renderer.compile` při načtení | — |
| 32 | DOM UI překreslované každý snímek | ručně | měnit jen při změně hodnoty | měřič fps v dev režimu |
| 33 | `Date.now()` pro měření | ručně | `performance.now()` | časová razítka do deníku |
| 34 | Ztráta WebGL kontextu = černá obrazovka | D4 | obsluha + hláška | — |

## Testy a ověřování

| # | Antipattern | Pozná | Náprava | V pořádku, když |
|---|---|---|---|---|
| 35 | Žádný test, „vypadá to, že to jde“ | G1 | dýmový test v Playwrightu | skica S0 |
| 36 | Náhoda bez semínka (neopakovatelné testy a generování) | ručně | seedovaný RNG (mulberry32), semínko v nastavení | čistě kosmetický šum |
| 37 | Výkon měřený ve swiftshaderu | F2 | měřit na T460, zapsat atestaci | relativní srovnání A/B ve stejném prostředí |
| 38 | Hádání příčiny místo bisekce | ručně | `git bisect`, zúžení vstupu | — |
| 39 | Velký skok bez průběžných testů (big bang) | ručně | malé kroky, test po každém | — |

## Spolupráce AI a sešen

| # | Antipattern | Pozná | Náprava | V pořádku, když |
|---|---|---|---|---|
| 40 | Dvě sešny upravují stejný soubor | ručně, merge konflikty | zmrazený základ + smlouva (skill arena-podsesny, xengine) | — |
| 41 | Stav projektu jen v chatu | H5, J1 | CLAUDE.md, TODO.md, deník v repu | — |
| 42 | Přepis od nuly místo úprav („syndrom druhého systému“) | ručně | strangler: nové moduly vedle starých, postupná výměna | prototyp S0/S1, který splnil účel; zapiš `dec` |

## Jak katalog rozšiřovat

Nový antipattern přidej, až když se objeví ve **dvou projektech** (globální výtah `std.py digest --global`). U každého musí jít napsat sloupec „V pořádku, když“. Když nejde, je to spíš pravidlo než antipattern.
