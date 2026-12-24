# Podněty z projektu MORTAL

## 2026-12-09 · mortal · nástroj std log · nápad
- Co se stalo: `std.py log … | tail -0` (zahození výpisu) skončí tracebackem BrokenPipeError z `print(json.dumps(e))`;
  záznam se přesto zapíše, takže je to jen šum, ale vypadá to jako chyba.
- Návrh: v `main()` chytat `BrokenPipeError` (nebo `signal(SIGPIPE, SIG_DFL)`) a skončit kódem 0.

## 2026-12-09 · mortal · G3 · nápad
- Co audit řekl: G3 0/3 chyb má test – chyby jsou v továrnách (`tools/fighters`), `--ref` ukazuje na opravený zdroj.
- Co je v kódu: továrny potřebují cache dat mimo git (MakeHuman, mocap), takže test v CI nejde; výsledek továrny
  hlídá `test/unit/t_data.mjs` (frame data, boxy, počty spritů).
- Návrh: počítat jako „s testem“ i `--ref` na test, který hlídá výstup továrny, nebo zavést `--guard <test>` vedle `--ref`.

## 2026-12-10 · mortal · šablona std-shell · nápad
- Co se stalo: Ondřej chce hru celou anglicky; texty panelu `templates/std-shell.js` (Nastavení, Zvuk, Ovládání,
  O aplikaci, Vývojář, Konec, „Konflikty“…) jsou natvrdo česky, takže MORTAL má přeloženou kopii
  `src/std/std-shell.js`, která se od šablony rozchází (další aktualizace šablony se musí přenášet ručně).
- Návrh: texty šablony do jednoho slovníku `STR = { cs: {…}, en: {…} }` a volba `mountShell({ lang: 'en' })`
  (výchozí `cs`), samotest panelu v obou jazycích.

## 2026-12-24 · mortal · std session · nápad
- Co se stalo: sešna 2026-12-11/12 se zapsala do deníku až na konci (`session start` a `end` po sobě), výtah pak
  hlásí „Sešna trvala 0 min“ a časy pokusů jsou všechny z jedné minuty.
- Návrh: `std session start --at 2026-12-11T02:35` (zpětný začátek) a `std log … --at <čas>` pro zápis po události;
  výtah by pak nesl skutečnou délku a pořadí.

## 2026-12-24 · mortal · F4 a A4 · nápad
- Co audit řekl: F4 0,63 → 0,53 a A4 šířka složky 414 (hlášky hlasatele) po přidání obsahu, o který Ondřej požádal
  (12 arén, 63 zvuků prostředí, 27 hlášek ve dvou hlasech = 54 souborů); kód se nezměnil.
- Návrh: rozlišit obsah a kód (`std.content_dirs` nebo zvlášť rozpočet „obsah“), jinak každá nová aréna vypadá jako
  regrese ráčny a končí jen zápisem `warn` + `accept`.

## 2026-12-24 · mortal · G3 · připomínka
- Stále 4 ze 17 chyb s `--ref` na zdroj továrny (mh.py, render.py, movelib.py, arena_vysehrad.py): viz podnět
  2026-12-09 (`--guard <test>`). V MORTALu zatím TODO: testy továren v Pythonu bez Blenderu.
