#!/usr/bin/env python3
"""std — standardy softwarových projektů. Jen standardní knihovna Pythonu 3.9+.

  python3 std.py check  [repo] [--stage S2] [--ratchet] [--json]   audit + report
  python3 std.py accept [repo]                     uloží současný stav jako základnu (ráčna)
  python3 std.py init   [repo] [--stage S1] [--shell] [--docs]   založí project.json a .std/
  python3 std.py list   [--stage S2]               katalog 50 standardů
  python3 std.py map    [repo]                     vygeneruje docs/MAP.md
  python3 std.py stats  [repo] [--release]         .std/stats.json (+ dist/BUILD.json se SHA-256)
  python3 std.py log    <druh> "co" [volby]        zápis do deníku (viz references/denik.md)
  python3 std.py session start "popis" | end ["shrnutí"]
  python3 std.py digest [repo] [--global DIR --out FILE]
  python3 std.py waive  <ID> --reason "…" --until 2027-03-01
  python3 std.py attest <ID> <hodnota> [--key metrika] [--note "…"]
"""
import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import chk_app  # noqa: E402
import chk_code  # noqa: E402
import journal  # noqa: E402
import ops  # noqa: E402
import report  # noqa: E402
from scan import Repo  # noqa: E402

CATALOG = os.path.join(HERE, '..', 'standards.json')
CHECKS = {**chk_code.CHECKS, **chk_app.CHECKS}
ATTEST_DAYS = 90


def load_catalog():
    with open(CATALOG, encoding='utf-8') as h:
        return json.load(h)


def read_json(path, default):
    try:
        with open(path, encoding='utf-8') as h:
            return json.load(h)
    except (OSError, ValueError):
        return default


def context(root):
    project = read_json(os.path.join(root, 'project.json'), {})
    std = project.get('std') or {}
    entries, bad = journal.load(root)
    attest = read_json(os.path.join(root, '.std', 'attest.json'), {})
    today = dt.date.today()
    fresh = {}
    for k, a in attest.items():
        try:
            if (today - dt.date.fromisoformat(a['date'])).days <= ATTEST_DAYS:
                fresh[k] = a
        except (KeyError, ValueError):
            pass
    return {'project': project, 'std': std, 'journal': entries, 'journal_invalid': bad,
            'attest': fresh, 'waivers': read_json(os.path.join(root, '.std', 'waivers.json'), {})}


# ------------------------------------------------------------------ skórování
def fulfil(m, v):
    if v is None:
        return None
    s, h = m['soft'], m['hard']
    if s <= h:                         # méně je lépe
        if v <= s:
            return 1.0
        return 0.0 if v >= h else (h - v) / (h - s)
    if v >= s:                         # víc je lépe
        return 1.0
    return 0.0 if v <= h else (v - h) / (s - h)


def evaluate(std, out, waivers, stage, type_na=None):
    tier = dict(zip(['S0', 'S1', 'S2', 'S3'], std['tier']))
    r = {'id': std['id'], 'name': std['name'], 'cat': std['id'][0], 'check': std['check'],
         'tier': tier[stage], 'tiers': std['tier'], 'effort': std['effort'], 'fix': std['fix'],
         'detail': out.get('detail', []), 'metrics': []}
    fs = []
    for m in std['metrics']:
        v = out['values'].get(m['k'])
        f = fulfil(m, v)
        r['metrics'].append({**m, 'value': v, 'f': f})
        if f is not None:
            fs.append(f)
    f = min(fs) if fs else None
    cap = out.get('cap')
    if cap is not None:
        f = cap if f is None else min(f, cap)
    w = waivers.get(std['id'])
    if type_na:
        r.update(status='na', f=None, note=type_na)
    elif out.get('na'):
        r.update(status='na', f=None, note=out['na'])
    elif w and str(w.get('until', '')) >= dt.date.today().isoformat() and w.get('reason'):
        r.update(status='waived', f=f, note=f'výjimka do {w["until"]}: {w["reason"]}')
    elif f is None:
        r.update(status='unknown', f=None)
    else:
        measured = any(x['value'] is not None for x in r['metrics'])
        r.update(status='ok' if f >= 1 else ('fail' if f <= 0 else 'part'), f=round(f, 3),
                 gate_state=('fail' if f <= 0 else ('pass' if measured else 'unverified')))
    if r['status'] == 'unknown':
        r['gate_state'] = 'unverified'
    return r


def score(results, stages, stage):
    active = [r for r in results if r['tier'] in ('w', 'G') and r['status'] in ('ok', 'part', 'fail')]
    n = len(active) or 1
    shares = [sum(1 for r in active if r['f'] >= t) / n for t in (1.0, 0.75, 0.5)]
    target = stages[stage]['curve']
    gates = [r for r in results if r['tier'] == 'G' and r['status'] not in ('na', 'waived')]
    gate_fail = [r for r in gates if r.get('gate_state') == 'fail']
    gate_unv = [r for r in gates if r.get('gate_state') == 'unverified']
    curve_ok = all(a + 1e-9 >= b for a, b in zip(shares, target))
    return {'stage': stage, 'stage_name': stages[stage]['name'], 'active': len(active), 'shares': shares,
            'target': target, 'curve_ok': curve_ok, 'gates': len(gates),
            'gate_fail': [r['id'] for r in gate_fail], 'gate_unverified': [r['id'] for r in gate_unv],
            'met': curve_ok and not gate_fail and not gate_unv,
            'mean': round(sum(r['f'] for r in active) / n, 3) if active else 0}


def recommend(results, stage, k=5):
    nxt = {'S0': 'S1', 'S1': 'S2', 'S2': 'S3', 'S3': 'S3'}[stage]
    idx = ['S0', 'S1', 'S2', 'S3'].index(nxt)
    cand = []
    for r in results:
        if r['status'] in ('na', 'waived', 'ok'):
            continue
        f = r['f'] if r['f'] is not None else 0
        p = 0.0
        if r['tier'] == 'G':
            p += 300 if r.get('gate_state') == 'fail' else 150
        elif r['tier'] == 'w':
            p += (1 - f) * 100 / r['effort']
        elif r['tiers'][idx] == 'G':
            p += 40 + (1 - f) * 20
        else:
            continue
        if r['tier'] == 'G':
            p += (1 - f) * 100 / r['effort']
        cand.append((round(p, 1), r))
    cand.sort(key=lambda x: -x[0])
    def why(r):
        if r['tier'] == 'G':
            return {'fail': f'padlá brána {stage}', 'unverified': f'neověřená brána {stage}'}.get(
                r.get('gate_state'), f'brána {stage}, zatím částečně')
        return 'zvedne křivku' if r['tier'] == 'w' else f'brána {nxt}'
    return [{'id': r['id'], 'name': r['name'], 'priority': p, 'fix': r['fix'], 'effort': r['effort'], 'why_now': why(r)}
            for p, r in cand[:k]]


ESLINT_IDS = {'B2', 'B5', 'I4', 'G5'}


def ratchet(results, root, eslint=False):
    base = read_json(os.path.join(root, '.std', 'baseline.json'), {})
    prev = (base.get('results') or {})
    regs, trend = [], {}
    same_source = bool(base.get('eslint')) == bool(eslint)
    for r in results:
        if not same_source and r['id'] in ESLINT_IDS:   # jiný zdroj měření (odhad × ESLint): nesrovnávat
            trend[r['id']] = '≠'
            continue
        b = prev.get(r['id'])
        if not b or b.get('f') is None or r.get('f') is None:
            continue
        d = r['f'] - b['f']
        trend[r['id']] = '↑' if d > 0.01 else ('↓' if d < -0.01 else '=')
        if d < -0.01:
            regs.append(f'{r["id"]} {b["f"]:.2f} → {r["f"]:.2f}')
    return regs, trend, base.get('date')


def run_check(root, stage=None, eslint=False):
    cat = load_catalog()
    ctx = context(root)
    stage = stage or ctx['std'].get('stage') or ctx['project'].get('stage') or 'S1'
    repo = Repo(root, ctx['std'])
    ctx['eslint'] = None
    if eslint:
        import eslint_bridge
        ctx['eslint'] = eslint_bridge.run(repo, repo.source_files())
    results = []
    for s in cat['standards']:
        fn = CHECKS.get(s['id'])
        try:
            out = fn(repo, ctx) if fn else {'values': {}, 'na': 'kontrola chybí'}
        except Exception as ex:  # kontrola nesmí shodit audit
            out = {'values': {}, 'detail': [f'chyba kontroly: {ex!r}']}
        typ = ctx['std'].get('type', 'app')
        tdef = cat.get('types', {}).get(typ, {})
        type_na = f'netýká se (typ projektu: {tdef.get("name", typ)})' if s['id'] in tdef.get('na', []) else None
        results.append(evaluate(s, out, ctx['waivers'], stage, type_na))
    sc = score(results, cat['stages'], stage)
    regs, trend, base_date = ratchet(results, root, eslint and bool((ctx['eslint'] or {}).get('ok')))
    return {'std_version': cat['version'], 'date': dt.datetime.now().isoformat(timespec='minutes'),
            'root': os.path.abspath(root), 'project': ctx['project'].get('name') or os.path.basename(os.path.abspath(root)),
            'version': ctx['project'].get('version') or (read_json(os.path.join(root, 'package.json'), {}) or {}).get('version'),
            'stage': stage, 'type': ctx['std'].get('type', 'app'), 'score': sc, 'results': results, 'recommend': recommend(results, stage),
            'regressions': regs, 'trend': trend, 'baseline_date': base_date,
            'categories': cat['categories'], 'stages': cat['stages'],
            'eslint': (ctx['eslint'] or {}).get('why') if eslint else 'nepoužit (--eslint)'}


def main(argv=None):
    ap = argparse.ArgumentParser(prog='std', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check'); c.add_argument('repo', nargs='?', default='.'); c.add_argument('--stage')
    c.add_argument('--ratchet', action='store_true'); c.add_argument('--json', action='store_true')
    c.add_argument('--no-html', action='store_true'); c.add_argument('--out')
    c.add_argument('--eslint', action='store_true', help='přesná čísla z ESLintu (B2, B5, I4, G5); potřebuje node')
    a = sub.add_parser('accept'); a.add_argument('repo', nargs='?', default='.'); a.add_argument('--stage')
    a.add_argument('--eslint', action='store_true')
    i = sub.add_parser('init'); i.add_argument('repo', nargs='?', default='.'); i.add_argument('--stage', default='S1')
    i.add_argument('--shell', action='store_true'); i.add_argument('--docs', action='store_true')
    i.add_argument('--minimal', action='store_true', help='jen project.json a .std/ (repa s vlastníky oblastí)')
    i.add_argument('--type', default='app', choices=['app', 'library', 'tool'], help='typ projektu: app (výchozí), library, tool')
    lst = sub.add_parser('list'); lst.add_argument('--stage')
    m = sub.add_parser('map'); m.add_argument('repo', nargs='?', default='.')
    st = sub.add_parser('stats'); st.add_argument('repo', nargs='?', default='.'); st.add_argument('--release', action='store_true')
    lg = sub.add_parser('log'); lg.add_argument('kind', choices=sorted(journal.KINDS)); lg.add_argument('what')
    for opt in ('--res', '--why', '--revisit', '--tags', '--ref', '--alt', '--env', '--repo'):
        lg.add_argument(opt)
    for opt in ('--min', '--imp', '--conf', '--risk', '--n'):
        lg.add_argument(opt, type=int)
    se = sub.add_parser('session'); se.add_argument('action', choices=['start', 'end']); se.add_argument('label', nargs='?', default='')
    se.add_argument('--repo', default='.'); se.add_argument('--env')
    dg = sub.add_parser('digest'); dg.add_argument('repo', nargs='?', default='.'); dg.add_argument('--global', dest='glob')
    dg.add_argument('--out')
    wv = sub.add_parser('waive'); wv.add_argument('id'); wv.add_argument('--reason', required=True)
    wv.add_argument('--until', required=True); wv.add_argument('--repo', default='.')
    at = sub.add_parser('attest'); at.add_argument('id'); at.add_argument('value', type=float)
    at.add_argument('--key'); at.add_argument('--note', default=''); at.add_argument('--repo', default='.')
    args = ap.parse_args(argv)

    if args.cmd == 'check':
        rep = run_check(args.repo, args.stage, args.eslint)
        outdir = args.out or os.path.join(args.repo, '.std', 'out')
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, 'last.json'), 'w', encoding='utf-8') as h:
            json.dump(rep, h, ensure_ascii=False, indent=1)
        if not args.no_html:
            with open(os.path.join(outdir, 'report.html'), 'w', encoding='utf-8') as h:
                h.write(report.html(rep))
        print(json.dumps(rep, ensure_ascii=False, indent=1) if args.json else report.text(rep))
        if not args.no_html:
            print(f'\nReport: {os.path.join(outdir, "report.html")}')
        return 1 if (args.ratchet and rep['regressions']) else 0
    if args.cmd == 'accept':
        rep = run_check(args.repo, args.stage, args.eslint)
        os.makedirs(os.path.join(args.repo, '.std'), exist_ok=True)
        base = {'std_version': rep['std_version'], 'date': rep['date'], 'stage': rep['stage'],
                'eslint': bool(args.eslint and str(rep.get('eslint', '')).startswith('ESLint')),
                'results': {r['id']: {'f': r['f'], 'values': {m['k']: m['value'] for m in r['metrics']}}
                            for r in rep['results']}}
        with open(os.path.join(args.repo, '.std', 'baseline.json'), 'w', encoding='utf-8') as h:
            json.dump(base, h, ensure_ascii=False, indent=1)
        print(f'Základna uložena ({rep["date"]}), průměr plnění {rep["score"]["mean"]:.2f}.')
        return 0
    if args.cmd == 'list':
        print(report.catalog(load_catalog(), args.stage))
        return 0
    if args.cmd == 'init':
        print(ops.init(args.repo, args.stage, args.shell, args.docs, HERE, args.minimal, args.type))
        return 0
    if args.cmd == 'map':
        print(ops.make_map(args.repo))
        return 0
    if args.cmd == 'stats':
        print(json.dumps(ops.stats(args.repo, args.release), ensure_ascii=False, indent=1))
        return 0
    if args.cmd == 'log':
        root = args.repo or '.'
        project = read_json(os.path.join(root, 'project.json'), {})
        kw = {'r': args.res, 'why': args.why, 'revisit': args.revisit, 'ref': args.ref, 'alt': args.alt,
              'min': args.min, 'imp': args.imp, 'conf': args.conf, 'risk': args.risk, 'n': args.n,
              'tags': [t.strip() for t in args.tags.split(',')] if args.tags else None}
        if args.env:
            env = journal.current_env(root, project)
            env.update(dict(p.split('=', 1) for p in args.env.split(',') if '=' in p))
            kw['env'] = env
        e = journal.append(root, project, args.kind, args.what, **kw)
        print(json.dumps(e, ensure_ascii=False))
        return 0
    if args.cmd == 'session':
        root = args.repo
        project = read_json(os.path.join(root, 'project.json'), {})
        if args.action == 'start':
            env = dict(p.split('=', 1) for p in (args.env or '').split(',') if '=' in p)
            s = journal.session_start(root, args.label or 'sešna', env)
            journal.append(root, project, 'sess', f'start: {s["label"]}', min=0)
            print(f'Sešna {s["id"]} začala {s["start"]}.')
        else:
            s = journal.session_get(root)
            mins = 0
            if s.get('start'):
                mins = round((dt.datetime.now() - dt.datetime.fromisoformat(s['start'])).total_seconds() / 60)
            journal.append(root, project, 'sess', f'konec: {args.label or s.get("label", "")}', min=0, why=f'trvání {mins} min')
            print(journal.digest(root, project).split('\n## ')[0])
            print(f'Sešna trvala {mins} min. Výtah: .std/digest.md')
        return 0
    if args.cmd == 'digest':
        if args.glob:
            out = args.out or os.path.join(args.glob, 'global.md')
            print(journal.digest_global(args.glob, out))
        else:
            print(journal.digest(args.repo, read_json(os.path.join(args.repo, 'project.json'), {})))
        return 0
    if args.cmd == 'waive':
        print(ops.waive(args.repo, args.id, args.reason, args.until))
        return 0
    if args.cmd == 'attest':
        print(ops.attest(args.repo, args.id, args.value, args.key, args.note))
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
