"""Výstupy auditu: krátký text pro terminál a AI, jednostránkový HTML report, katalog."""
import html as _h

SYM = {'ok': '●', 'part': '◐', 'fail': '○', 'unknown': '·', 'na': '–', 'waived': '✱'}
TIER = {'-': 'vyp.', 'i': 'info', 'w': 'počítá se', 'G': 'brána'}


def _fmt(v):
    if v is None:
        return '?'
    return f'{v:g}' if isinstance(v, (int, float)) else str(v)


def _metrics(r):
    return ', '.join(f'{m["k"]}={_fmt(m["value"])} ({_fmt(m["soft"])}/{_fmt(m["hard"])})' for m in r['metrics'])


def _regressions(rep, hint=''):
    if not rep.get('baseline_date'):
        return 'základna zatím není' + hint
    skipped = sum(1 for t in rep['trend'].values() if t == '≠')
    return ('; '.join([', '.join(rep['regressions']) or 'žádné']
                      + ([f'kryté výjimkou: {", ".join(rep["waived_regressions"])}'] if rep.get('waived_regressions') else [])
                      + ([f'{skipped} standardů se měří jinak než ve verzi {rep.get("baseline_version")}, nesrovnáno'] if skipped else [])))


def text(rep):
    sc = rep['score']
    lines = [f'std {rep["std_version"]} · {rep["project"]} {rep.get("version") or ""} · etapa {rep["stage"]} '
             f'{sc["stage_name"]} · {rep["date"]}']
    if rep.get('eslint'):
        lines.append(f'ESLint: {rep["eslint"]}')
    if sc['met']:
        lines.append(f'VERDIKT: ✓ etapa {rep["stage"]} splněna (průměr plnění {sc["mean"]:.2f})')
    else:
        why = []
        if sc['gate_fail']:
            why.append('padlé brány: ' + ', '.join(sc['gate_fail']))
        if sc['gate_unverified']:
            why.append('neověřené brány: ' + ', '.join(sc['gate_unverified']))
        if not sc['curve_ok']:
            why.append('křivka pod cílem')
        lines.append(f'VERDIKT: ✗ etapa {rep["stage"]} nesplněna — ' + ' | '.join(why))
    labels = ['100 %', '≥75 %', '≥50 %']
    parts = [f'{labels[i]}: {round(100 * a)} % (cíl {round(100 * b)} %) {"✓" if a + 1e-9 >= b else "✗"}'
             for i, (a, b) in enumerate(zip(sc['shares'], sc['target']))]
    lines.append(f'Křivka ({sc["active"]} počítaných): ' + ' | '.join(parts))
    cats = []
    for c, name in rep['categories'].items():
        rs = [r for r in rep['results'] if r['cat'] == c]
        cats.append(f'{c} ' + ''.join(SYM[r['status']] if r['tier'] != '-' else ' ' for r in rs))
    lines.append('Kategorie: ' + '  '.join(cats) + '   (● splněno ◐ částečně ○ ne · neověřeno – netýká se ✱ výjimka)')
    if rep['recommend']:
        lines.append('Co teď:')
        for i, x in enumerate(rep['recommend'], 1):
            lines.append(f' {i}. {x["id"]} {x["name"]} [{x["why_now"]}, úsilí {x["effort"]}] — {x["fix"]}')
    lines.append('Regrese proti základně: ' + _regressions(rep, ' (std accept)'))
    lines.append('Nesplněné a neověřené (tier v této etapě):')
    for r in rep['results']:
        if r['tier'] == '-' or r['status'] in ('ok', 'na'):
            continue
        f = '—' if r['f'] is None else f'{r["f"]:.2f}'
        det = ('; '.join(r['detail'][:2]))[:160]
        lines.append(f' {r["id"]} [{r["tier"]}|{r["check"]}] {f} {r["name"]}: {_metrics(r)}' + (f' — {det}' if det else '')
                     + (f' — {r["note"]}' if r.get('note') else ''))
    return '\n'.join(lines)


CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--mut:#6b6a66;--card:#fff;--line:#e6e3dc;--ok:#2e7d32;--part:#b26a00;--fail:#c62828;
--unk:#9e9e9e;--na:#d6d3cc;--wv:#6a4fb3;--acc:#1f5f8b}
@media(prefers-color-scheme:dark){:root{--bg:#161614;--fg:#ecebe6;--mut:#a3a19a;--card:#1f1f1c;--line:#34332f;--na:#3b3a36}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:28px 20px 60px}h1{font-size:22px;margin:0}h2{font-size:16px;margin:28px 0 10px}
.sub{color:var(--mut);font-size:13px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.verdict{display:flex;gap:16px;align-items:center;margin-top:16px}.big{font-size:40px;line-height:1}
.ok{color:var(--ok)}.fail{color:var(--fail)}.part{color:var(--part)}
.curve .row{display:grid;grid-template-columns:150px 1fr 120px;gap:12px;align-items:center;margin:6px 0}
.bar{position:relative;height:12px;background:var(--na);border-radius:6px;overflow:visible}
.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:6px}.bar b{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--fg)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px}
.tile{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--unk);border-radius:10px;padding:10px 12px}
.tile .dots span{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:4px;background:var(--na)}
.s-ok{background:var(--ok)!important}.s-part{background:var(--part)!important}.s-fail{background:var(--fail)!important}
.s-unknown{background:var(--unk)!important}.s-waived{background:var(--wv)!important}.s-off{opacity:.25}
ol.todo li{margin:6px 0}.pill{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;border:1px solid var(--line);color:var(--mut)}
table{width:100%;border-collapse:collapse;font-size:13.5px}td,th{border-bottom:1px solid var(--line);padding:6px 6px;vertical-align:top;text-align:left}
tr.off{opacity:.45}td.f{width:90px}.mini{height:8px;background:var(--na);border-radius:4px}.mini i{display:block;height:8px;border-radius:4px}
details summary{cursor:pointer;color:var(--acc)}code{font-size:12.5px}
"""


def _color(st):
    return {'ok': 'var(--ok)', 'part': 'var(--part)', 'fail': 'var(--fail)', 'waived': 'var(--wv)'}.get(st, 'var(--unk)')


def html(rep):
    e = _h.escape
    sc = rep['score']
    out = [f'<!DOCTYPE html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>std · {e(rep["project"])}</title><style>{CSS}</style></head><body><main>',
           f'<h1>{e(rep["project"])} <span class="sub">{e(str(rep.get("version") or ""))}</span></h1>',
           f'<div class="sub">Standardy {e(rep["std_version"])} · etapa <b>{rep["stage"]} {e(sc["stage_name"])}</b> · {e(rep["date"])}</div>']
    if sc['met']:
        vt, vs, cls = '✓', f'Etapa {rep["stage"]} je splněná.', 'ok'
    else:
        bits = []
        if sc['gate_fail']:
            bits.append('padlé brány ' + ', '.join(sc['gate_fail']))
        if sc['gate_unverified']:
            bits.append('neověřené brány ' + ', '.join(sc['gate_unverified']))
        if not sc['curve_ok']:
            bits.append('křivka pod cílem')
        vt, vs, cls = '✗', f'Etapa {rep["stage"]} zatím není splněná: ' + '; '.join(bits) + '.', 'fail'
    out.append(f'<div class="card verdict"><div class="big {cls}">{vt}</div><div><b>{e(vs)}</b><div class="sub">'
               f'Průměrné plnění počítaných standardů {sc["mean"]:.2f}. Regrese: '
               f'{e(_regressions(rep))}.</div></div></div>')
    out.append('<h2>Křivka plnění</h2><div class="card curve">')
    for lab, a, b in zip(['plně (100 %)', 'aspoň na 75 %', 'aspoň na 50 %'], sc['shares'], sc['target']):
        col = 'var(--ok)' if a + 1e-9 >= b else 'var(--fail)'
        out.append(f'<div class="row"><div>{lab}</div><div class="bar"><i style="width:{100 * a:.0f}%;background:{col}"></i>'
                   f'<b style="left:{100 * b:.0f}%"></b></div><div>{100 * a:.0f} % <span class="sub">cíl {100 * b:.0f} %</span></div></div>')
    out.append(f'<div class="sub">Počítá se {sc["active"]} standardů s úrovní „počítá se“ nebo „brána“; svislá čára je cíl etapy.</div></div>')
    if rep['recommend']:
        out.append('<h2>Co udělat teď</h2><div class="card"><ol class="todo">')
        for x in rep['recommend']:
            out.append(f'<li><b>{x["id"]} {e(x["name"])}</b> <span class="pill">{e(x["why_now"])}</span> '
                       f'<span class="pill">úsilí {x["effort"]}</span><br><span class="sub">{e(x["fix"])}</span></li>')
        out.append('</ol></div>')
    out.append('<h2>Kategorie</h2><div class="grid">')
    for c, name in rep['categories'].items():
        rs = [r for r in rep['results'] if r['cat'] == c]
        act = [r for r in rs if r['tier'] in ('w', 'G') and r['status'] in ('ok', 'part', 'fail')]
        worst = 'ok' if act and all(r['status'] == 'ok' for r in act) else (
            'fail' if any(r['status'] == 'fail' for r in act) else ('part' if act else 'unknown'))
        dots = ''.join(f'<span title="{r["id"]} {e(r["name"])}" class="s-{r["status"] if r["status"] not in ("na",) else "x"}'
                       f'{" s-off" if r["tier"] == "-" else ""}"></span>' for r in rs)
        out.append(f'<div class="tile" style="border-left-color:{_color(worst)}"><b>{c}</b> {e(name)}<div class="dots">{dots}</div></div>')
    out.append('</div><div class="sub" style="margin-top:6px">zelená splněno · oranžová částečně · červená ne · šedá neověřeno nebo netýká se · fialová výjimka · bledé = v této etapě vypnuto</div>')
    out.append(f'<h2>Všech {len(rep["results"])} standardů</h2><div class="card"><table><tr><th>ID</th><th>Standard</th><th>Úroveň</th><th>Plnění</th><th>Měření (cíl / mez)</th></tr>')
    for r in rep['results']:
        f = r['f']
        bar = (f'<div class="mini"><i style="width:{100 * f:.0f}%;background:{_color(r["status"])}"></i></div>'
               f'{f:.2f} {rep["trend"].get(r["id"], "")}') if f is not None else e({'na': 'netýká se', 'unknown': 'neověřeno'}.get(r['status'], '?'))
        meas = '<br>'.join(f'{e(m["label"])}: <b>{e(_fmt(m["value"]))}</b> <span class="sub">({e(_fmt(m["soft"]))} / {e(_fmt(m["hard"]))} {e(m.get("unit", ""))})</span>'
                           for m in r['metrics'])
        det = r['detail'] + ([r['note']] if r.get('note') else [])
        det_html = f'<details><summary>detail</summary>{"<br>".join(e(d) for d in det)}<br><i>{e(r["fix"])}</i></details>' if det else ''
        out.append(f'<tr class="{"off" if r["tier"] == "-" else ""}"><td><b>{r["id"]}</b></td><td>{e(r["name"])}'
                   f' <span class="pill">{e(r["check"])}</span>{det_html}</td><td>{TIER[r["tier"]]}</td><td class="f">{bar}</td><td>{meas}</td></tr>')
    out.append('</table></div>')
    out.append(f'<p class="sub">Znovu: <code>python3 std.py check {e(rep["root"])}</code> · uložit základnu: <code>std.py accept</code> · '
               'kontrola „heur“ je odhad, před opravou ověř v kódu; „semi“ potřebuje měření (<code>std.py attest</code>).</p>')
    out.append('</main></body></html>')
    return ''.join(out)


def catalog(cat):
    rows = ['| ID | Standard | Kontrola | S0 S1 S2 S3 | Metriky (cíl / mez) |', '|---|---|---|---|---|']
    for s in cat['standards']:
        tiers = ' '.join(s['tier'])
        ms = '; '.join(f'{m["label"]} {m["soft"]}/{m["hard"]}{" " + m.get("unit", "") if m.get("unit") else ""}' for m in s['metrics'])
        rows.append(f'| {s["id"]} | {s["name"]} | {s["check"]} | {tiers} | {ms} |')
    head = ['Úrovně: - vypnuto, i informace, w počítá se do křivky, G brána.',
            'Křivky etap: ' + '; '.join(f'{k} {v["name"]} {"/".join(str(round(100 * x)) for x in v["curve"])} %'
                                         for k, v in cat['stages'].items()), '']
    return '\n'.join(head + rows)
