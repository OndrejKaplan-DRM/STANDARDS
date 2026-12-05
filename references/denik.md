# Experimentální deník (standardy J1–J5)

Deník je paměť přes sešny: co jsme zkusili, co vyšlo, co ne a za jakých podmínek, kolik to stálo a proč jsme se rozhodli. Nemá popisovat každý krok. Má zachytit to, co by budoucí sešna chtěla vědět, než začne.

## Tři zásady

1. **Surový záznam se nemaže, výtahy se odvozují.** `.std/journal.jsonl` je jen přidávaný. 10 000 záznamů je asi 4 MB, git je komprimuje a grep je projde za milisekundy. Úrovně „čím starší, tím mlhavější“ proto nejsou mazání dat, ale **pohledy**: L1 sešny, L2 výtah projektu, L3 globální výtah. Všechny se přepočítají celé.
2. **Drahá je pozornost, ne místo.** Úzké hrdlo je kontext AI, ne disk. Na začátku sešny se čte výtah (≤ 1 500 slov) a lekce (≤ 40 řádků), nikdy celý deník.
3. **Neúspěch je podmíněný.** Každý `fail` nebo `dead` nese `env` (prohlížeč, verze knihoven, GPU) a `revisit` (kdy to zkusit znovu). Výtah sám hlásí „Znovu zvážit“, když termín prošel nebo se prostředí změnilo. Tím je vyřešený případ „zavrhla jsem to v lednu 2027 v Chrome a ve Firefoxu by to šlo“.

## Kdy zapsat (spouštěčem je událost, ne hodiny)

| Událost | Druh | Příklad |
|---|---|---|
| Pokus skončil (jakkoli) | `exp` + `--res ok/fail/mixed/open/dead` | instancing stromů: ok, 900 → 40 volání kreslení |
| Rozhodnutí s alternativami | `dec` + `--alt` | Rapier místo cannon-es |
| Chyba s nalezenou příčinou | `bug` + `--ref test/...` | NaN v kolizi: dělení nulovou délkou normály |
| Něco stálo 2× víc, než se čekalo, nebo přes 30 min | `warn` | build s patchi se rozpadá po každé změně kotvy |
| Osvědčený postup, který se vyplatí opakovat | `win` | screenshot jako mřížka 3×3 místo 9 obrázků |
| Výsledek testů v milníku | `test` | 46/48, padá t17 a t35 |
| Začátek a konec sešny | `session start/end` | měří čas automaticky |

**Pod rozlišovací schopností deníku** (nezapisuje se): přejmenování, překlep, rutinní běh testů beze změny, opakování stejného kroku se stejným výsledkem. 200 stejných pokusů = **jeden** záznam s `--n 200`. Testy aplikace se ale zapisují vždy v milníku (`test`).

Orientační hustota: 1–2 záznamy na 15 minut práce, ale jen když se stala událost z tabulky. Tvůj návrh „každých 5–10 minut“ by vyráběl výplň. Čas se měří sám: `session start` uloží začátek a každý záznam dostane `min` od předchozího záznamu v sešně.

## Pole záznamu

```json
{"t":"2026-12-05T20:14:03","p":"xengine","s":"2026-12-05-fire-lod","k":"exp","x":"LOD ohně podle vzdálenosti",
 "r":"fail","why":"blikání při přechodu L2→L3, alfa nesedí","min":35,"imp":4,"conf":3,"risk":2,
 "env":{"three":"0.187.0","browser":"chrome-131","gpu":"HD 520"},"revisit":"three>=0.190|firefox|2027-06",
 "tags":["lod","fire"],"ref":"commit 3f2a1c9","n":1}
```

| Pole | Význam | Kdo vyplní |
|---|---|---|
| `t`, `p`, `s` | čas, projekt, sešna | nástroj |
| `k`, `x` | druh, co (≤ 200 znaků) | ty |
| `r` | ok, fail, mixed, open, dead | u `exp` a `test` |
| `why` | proč, poučení (≤ 400 znaků) | ty; u fail povinně příčina nebo hypotéza |
| `min` | cena v minutách | nástroj (od předchozího záznamu), přepíšeš `--min` |
| `imp` | 1–5: jak moc bych to chtěla vědět za rok | ty; výchozí 2 |
| `conf` | 1–5: jistota závěru | ty; výchozí 3 |
| `risk` | 1–5: jak riskantní krok to byl (tvůj nápad, ponechán) | volitelné |
| `env` | otisk prostředí | nástroj (project.json env + verze knihoven + `--env`) |
| `revisit` | podmínka návratu: datum `2027-06`, verze `three>=0.190`, slovo `firefox` | ty; u fail povinné (J2) |
| `tags`, `ref`, `alt`, `n` | témata, odkaz na commit nebo test, alternativy, počet opakování | ty |

Klíče jsou krátké, ale čitelné. Žádné neprůhledné zkratky typu `rp256a3`: šetří málo (git i gzip opakující se řetězce komprimují), rozbíjí grep a bez slovníku je záznam nečitelný. Ze tvého nápadu zbylo to dobré: **řízený slovník** (`k`, `r`, štítky) a krátký slug projektu.

## Výtahy a „stránkování“

- `std.py digest` přepočítá `.std/digest.md` a `.std/digest.json` celé. Trvá milisekundy i pro desetitisíce záznamů, proto není potřeba inkrementální přeřazování po N záznamech.
- Váha vzpomínky: `imp × (1 + ln(1 + min·n)/2) × vyhasínání`, poločas 120 dní. Záznamy `imp 5` nevyhasnou nikdy, `imp 4` neklesnou pod 60 %. Neúspěch má váhu ×1,3. To je tvoje „hluboká vzpomínka je mlhavá, ale pocit (varování) zůstává intenzivní“.
- Drahé je jen kurátorské psaní lekcí do `.std/lessons.md`. Dělá se, když za výtahem leží **50 a víc** nových záznamů (J4: měkká mez 50, tvrdá 150), nebo na konci sešny. To je tvůj krok N = 100 ± 20, jen menší, protože lekce mají být čerstvé.
- Hlídání ceny údržby: deník a výtahy smí zabrat nejvýš 5 % času sešny. Když víc, zapisuj méně, ne podrobněji.

## Lekce (`.std/lessons.md`)

Max 40 řádků. Každý řádek: pravidlo + rozsah + důkaz.

```text
- [xEngine, three 0.187] Instancovat stromy od 50 kusů; pod 50 se nevyplatí. (3× exp ok, 2026-11)
- [všude] Esc při zamčené myši nedorazí; pauzu spouštět ztrátou zámku. (bug 2026-10-12, xDOOM)
```

Lekce s rozsahem „všude“ se kopírují do globálního deníku (L3).

## Globální deník přes projekty (superskill)

Žije v repu STANDARDS ve složce `denik/`: `denik/journal/<projekt>.jsonl`, `denik/lessons.md`, `denik/global.md`. Na konci sešny se projektový deník zkopíruje (přepíše) do `denik/journal/<projekt>.jsonl` a spustí se:

```text
python3 STANDARDS/scripts/std.py digest --global STANDARDS/denik/journal --out STANDARDS/denik/global.md
```

`global.md` ukáže témata, která selhala ve **2 a více projektech**: to jsou kandidáti na nové pravidlo ve skillu nebo na nový antipattern. Pravidlo zobecni až po druhém projektu, ne po prvním (ochrana proti přeučení).

## Souběžné sešny

`.std/.gitattributes` obsahuje `journal.jsonl merge=union`: když dvě větve přidají řádky, sloučení je spojí bez konfliktu (ověřeno 2026-12-05). Pořadí řádků po sloučení nemusí být časové; výtah řadí podle váhy, ne podle pořadí.

## Pasti

- Zápis až na konci sešny: polovina věcí se zapomene a čas `min` je nesmyslný. Zapisuj hned.
- Neúspěch bez `why`: nepoužitelný. Aspoň hypotéza s `--conf 2`.
- „Nikdy nepoužívat X“ v lekcích: vždy s rozsahem a podmínkou.
- Deník ve skillu: soubory skillu jsou jen pro čtení. Deník žije v repu projektu a kopie v `STANDARDS/denik/`.
