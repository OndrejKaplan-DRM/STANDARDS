# Podněty z projektu Domeček (C#, .NET 8, Raylib-cs, OpenGL 3.3)

## 2026-12-24 · domecek · G1, D3, B*, C* · chybějící kontrola (C#)
- Co audit řekl: G1 `smoke=0` („npm test: ne; souborů testů: 0“), D3 „řízený konec nenalezen“, B a C bez měření (–).
- Co je v kódu: 69 souborů `.cs` (~15 900 řádků); testy `tools/Domecek.Headless` (60 + 69 testů, spouští CI
  `dotnet run --project tools/Domecek.Headless -c Release -- test wad/freedoom1.wad …`); konec `Menu.cs:62` → `GameSession.QuitRequested`
  → `DesktopApp.cs:612 Raylib.CloseWindow()`.
- Návrh: stejný jako Paint-Boy 2026-12-09 bod 1 (`.cs` do `CODE_EXT`, G1 z `project.json` → `std.test`). Pro C# D3 přijmout
  `CloseWindow|Application.Exit|QuitRequested`. Domeček má `std.test` v `project.json` vyplněné pro budoucí kontrolu.
- V projektu: výjimky G1 a D3 do 2027-03-31; ruční měření B1, B2, B5, C2, E2, G5 skriptem `tools/cs_audit.py` (stejné meze jako katalog).
- Stav: otevřený

## 2026-12-24 · domecek · B1, B5 · falešný klid
- Co audit řekl: po přidání dvou pomocných skriptů `tools/map.py` a `tools/cs_audit.py` se kategorie B změnila z „–“ na zelenou
  (B1 ●, B5 ●), i když měří jen 2 soubory Pythonu ze 71. Kód hry má ve skutečnosti 5 souborů nad 600 řádků a 14 funkcí nad 80.
- Návrh: když kódové kontroly vidí méně než polovinu zdrojových souborů repa (podle přípon, které katalog nezná), označit
  standard jako „neověřeno“ s poznámkou o pokrytí, ne jako splněný.
- Stav: otevřený

## 2026-12-24 · domecek · J1 · nápad
- Projekt dostal `.std/` až v předávce po dvou dnech práce; deník pak dopsán zpětně a všechny záznamy mají čas předávky.
  `std log` nemá volbu pro čas události (`--at 2026-12-13T16:52`), takže výtah ukazuje „sešna 6 min“ a ceny témat 0 min.
- Návrh: volba `--at` (ISO čas) pro zpětné záznamy, ve výtahu označit „dopsáno zpětně“.
- Stav: otevřený

## 2026-12-24 · domecek · typ desktop · nápad
- Domeček je okenní hra (OpenGL přes raylib), ne webová: D4 (webglcontextlost) a F4 (vstupní HTML/JS) nedávají smysl, E1 panel
  má vlastní menu, F1/F2 profily by měly číst `project.json` → `profiles`. Podporuje návrh typu `desktop` z Paint-Boy bod 3.
- Stav: otevřený
