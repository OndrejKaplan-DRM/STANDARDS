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
