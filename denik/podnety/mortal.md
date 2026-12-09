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
