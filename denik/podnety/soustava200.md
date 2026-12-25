# Podněty ze Sluneční soustavy 200
- 2026-12-17: Repo připojené ke STANDARDS až na konci dlouhé sešny → 25 záznamů dopsaných zpětně se stejným časem. Návrh:
  `std log … --at "2026-12-17T02:04"` (čas události) a `session start --at`, aby výtah neukazoval falešné trvání a „cenu témat“.
- 2026-12-17: A2 hlásí `tools/archiv/func.mjs`, `func2.mjs` jako kopie s datem/verzí – ověřit, zda jde o skutečné kopie (archiv
  pokusů z 1.x), nebo o falešný poplach na jméno `archiv/`.

- 2026-12-22: SKILL.md §5: systém skillů nahradí `$0` v příkazu `awk '!s[$0]++'` prvním slovem argumentu vyvolání
  (`/sw-standardy Kristino, …` ukázal `awk '!s[Kristino,]++'`). S jednoslovným argumentem (např. `audit`) awk vypíše jen první
  řádek a `mv` přepíše globální deník jedním řádkem (ověřeno: `printf 'a\nb\nc\n' | awk '!s[audit]++'` → `a`). Návrh:
  `awk '!s[$(0)]++'` (v awk stejný význam, ověřeno: vypíše a b c; zda ho systém skillů nechá být, neověřeno), nebo příkaz
  `std journal-merge`. CLAUDE.md projektů, které příkaz opisují, se to netýká.
- 2026-12-22: k podnětu `--at` ze 17. 12. znovu: 12 záznamů P16 dopsaných zpětně ve 23:06 za události 21:52–23:00.
- 2026-12-23: k podnětu `$0` ze 22. 12.: synchronizovaný skill sw-standardy od 22. 12. 23:31 ukazuje `awk '!s[$(0)]++'` (opraveno),
  ale `SKILL.md` v tomto repu má v §5 starší znění „zkopíruj `.std/journal.jsonl`“ bez `awk` – skill v účtu a repo se rozcházejí.
- 2026-12-25: rozbor deníku projektu (361 záznamů, 91 chyb) ukázal dvě věci, které by mohl hlásit `std digest` sám: podíl záznamů, které vznikly
  po třech a víc v téže minutě (dnes 63 %, 17. 12. 94 % – zápis po kroku, ne při události), a podíl chyb, u kterých není poznat, kdo je našel
  (77 z 91). Návrh: pole `--by zkouska|oko|uzivatel` u `std log bug`; pak jde spočítat, které kontroly se vyplácejí.
