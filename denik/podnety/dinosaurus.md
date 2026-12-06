# Podněty z Dinosaura

První proutek 2026-12-06 (sw-standardy 1.3.0, etapa S2). Repo: převzatá hra z jiných AI, archiv verze 2.7 a nová verze 3 ve složce `dinos3/`.

## 2026-12-06 · dinosaurus · A2, A3, A4, B*, C*, G5, I1 · chybějící kontrola
- Co audit řekl: před úpravou křivka 32 / 38 / 51 %, padlé brány A3 a H1; nálezy B1, B2, C1, C2, G5 mířily do kódu staré verze (`zdroje/`, `puvodni_herni_zdroje/`).
- Co je v repu: archiv předchozí verze (332 souborů, 209 MB, sestavený soubor 60,8 MB), který autor výslovně nechce mazat. Nástroj nemá způsob, jak říct „tohle je archiv, nekontroluj ho jako kód“; složku `archiv*` navíc A2 počítá jako verzování kopírováním soubor po souboru.
- Jak jsem to obešla: archiv přesunut do `external/dinos-2.7/` (`is_vendor` ho vyřadí z kontrol kódu, A2, A4 a I1), A3 má výjimku do 2027-03-01. Jen přesunem archivu a hry do kořene vyskočila křivka na 52 / 62 / 78 % beze změny řádku kódu.
- Návrh: `std.archive_dirs` v `project.json`: vyřadit z kontrol kódu, A2 hlásit jednou („deklarovaný archiv, N souborů“), v A3 a reportu ukázat velikost zvlášť („strom 243 MB, z toho archiv 209 MB“) a doporučit přesun na větev. Do SKILL.md §6 řádek „archiv předchozí verze“.
- Stav: otevřený

## 2026-12-06 · dinosaurus · G1, G2, H1 · chybějící kontrola
- Co audit řekl: chybí manifest, build i test (H1 0/7).
- Co je v repu: projekt byl v podsložce `dinos3/` s vlastním `package.json`; nástroj čte `package.json` jen z kořene.
- Návrh: když v kořeni `package.json` není a v jediné podsložce ano, vypsat „projekt je v podsložce X: přesuň ho do kořene nebo spusť std v ní“ místo sedmi samostatných nálezů.
- Stav: otevřený

## 2026-12-06 · dinosaurus · H1 (std init) · chyba nástroje
- Co se stalo: `std init` zapsal do `project.json` `author: "Kristína (Claude)"` (git `user.name` v sandboxu je AI).
- Návrh: autora nebrat z gitu, když jméno obsahuje „Claude“ nebo e-mail `noreply@anthropic.com`; nechat prázdné a vypsat „doplň author“.
- Stav: otevřený

## 2026-12-06 · dinosaurus · F3 · falešný poplach
- Co audit řekl: „nástroj existuje (project.json), měření nezapsáno“, strop 0,5.
- Co je v repu: slovo `budgets` je klíč v `project.json`, který vytvořil sám `std init`; žádný měřicí nástroj tehdy neexistoval.
- Návrh: z hledání přítomnosti (`chk_app.py:126`, `repo.files[:5000]`) vyřadit `project.json`, `.std/` a dokumenty; hledat jen v kódu a testech.
- Stav: otevřený

## 2026-12-06 · dinosaurus · E1 · falešný poplach
- Co audit řekl: panel má 4 z 5, chybí „hudba a efekty zvlášť“.
- Co je v kódu: `src/ui/settings-schema.mjs` má volby `set.vol.music`, `set.vol.sfx` a `set.vol.ambience` (hlasitost zvlášť). Regex `chk_app.py:34` čeká pořadí „music…vol“, tady je „vol.music“.
- Návrh: přijmout obě pořadí (`vol\w*[.\s_-]*(music|hudb)` i dnešní) a české „hlasitost hudby“.
- Stav: otevřený (v projektu bez výjimky, E1 je 0,75)

## 2026-12-06 · dinosaurus · G4 · falešný poplach
- Co audit řekl: kontrola při startu chybí.
- Co bylo v kódu: `canvas.getContext('webgl2', { antialias: true, … })` v `try`, při neúspěchu přechod na Canvas 2D a obrazovka chyby s tlačítkem. Regex `chk_app.py:206` zná jen `getContext('webgl2')` bez druhého parametru.
- Jak jsem to vyřešila: kontrolu jsem vytáhla do pojmenované funkce `bootCheck` (schopnosti jdou do diagnostiky), takže je teď čitelná i pro regex.
- Návrh: povolit druhý parametr (`getContext\(\s*'webgl2'[^)]*\)`) a uznat přechod na náhradní vykreslování.
- Stav: otevřený

## 2026-12-06 · dinosaurus · I5 · falešný poplach
- Co audit řekl: integrita distribuce splněna.
- Co je v repu: `docs/v3.0.0/BUILD.json` je záznam staré verze v dokumentech, ne otisk aktuálního výstupu.
- Návrh: `BUILD.json` uznat jen v `dist_dirs` nebo v kořeni.
- Stav: otevřený

## 2026-12-06 · dinosaurus · D2 · nápad
- Hra staví scénu jednou a „Spustit znovu“ po řízeném konci je nové načtení stránky; cyklus „start → konec × N“ v jedné stránce neexistuje.
- Změřila jsem cyklus „běh → pád → menu × 10“ (geometrie, textury, programy, uzly stránky: 0 % přírůstku) a konec zvlášť (kontext vrácen, posluchače zrušené, smyčka stojí).
- Návrh: do `references/zivotni-cyklus.md` doplnit, že u aplikací s restartem přes načtení se D2 měří na vnitřním cyklu (hra, úroveň) a konec se ověřuje zvlášť.
- Stav: otevřený

## 2026-12-06 · dinosaurus · F3 · nápad
- Počty z `renderer.info` jdou změřit i bez GPU a stojí pár řádků: `view.stats()` + pole `render` v diagnostice + výpis ve zkoušce. Našly 1 905 volání kreslení a 853 tisíc trojúhelníků za běhu, o kterých 108 testů nevědělo.
- Návrh: do SKILL.md §3 krok „změř F3 hned při prvním proutku, je to levné“; do šablony `std-core.js` pomocnou funkci `renderStats(renderer)`.
- Stav: otevřený

## 2026-12-06 · dinosaurus · postup · nápad
- Hromadné `git rm` archivu z větve prostředí sešny odmítlo jako ničivou akci a autor měl dřív pravidlo „v repu nic nemaž“.
- Návrh: do SKILL.md §8 past: „Archiv ani originály v proutku nemaž, ani na větvi: přesuň (`git mv`), dej výjimku s datem a smazání nabídni Ondřejovi jako rozhodnutí s hotovým příkazem.“ a „po přesunu ověř otisky blobů před a po (`git ls-tree` × `git ls-files -s`)“.
- Stav: otevřený

## 2026-12-06 · dinosaurus · SKILL.md · nápad
- Ondřej požádal o aktualizaci skillu. Projektová sešna SKILL.md v repu nemění, proto šly úpravy jako návrh do karty skillů (uložená kopie): §3 krok 2 (tvar repa před prvním auditem), §3 měření F3 a D2 hned, §6 tři řádky adopce (archiv, podsložka, verzovaný hotový soubor), §8 sedm pastí (nic nemazat, otisky po přesunu, autor z gitu, pořadí commit → build → stats, localStorage ve výchozím parametru, srovnatelnost měření).
- Návrh: hlavní sešna STANDARDS text převezme do `SKILL.md` v repu, aby se uložená kopie a repo nerozešly.
- Stav: otevřený

## 2026-12-06 · dinosaurus · postup · nápad (doplnění)
- Postup „přesun + výjimka s datem + rozhodnutí s hotovým příkazem“ se osvědčil: Ondřej odebrání archivu schválil týž den jednou odpovědí („1/ ano, odeber“). Po odebrání: strom 243 → 34 MB, A3 0,77 bez výjimky, křivka 74 / 88 / 95 %, 0 nepřenosných jmen.
- Návrh: v reportu `std check` u výjimky na bráně vypsat „co by se stalo po odstranění příčiny“ (tady velikost stromu bez `external/`), aby rozhodnutí šlo udělat z jedné věty.
- Stav: otevřený
