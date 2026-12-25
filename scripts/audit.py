"""Audit repa: kontext, plnění standardů, křivka etapy, doporučení a ráčna."""
import datetime as dt
import json
import os
import re

import chk_app
import chk_code
import chk_desktop
import chk_lang
import chk_truth
import journal
from scan import CODE_EXT, Repo

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(HERE, '..', 'standards.json')
CHECKS = {**chk_code.CHECKS, **chk_lang.CHECKS, **chk_truth.CHECKS, **chk_app.CHECKS}
DESKTOP = {**CHECKS, **chk_desktop.CHECKS}
STAGES = ['S0', 'S1', 'S2', 'S3']
ATTEST_DAYS = 90
ESLINT_IDS = {'B2', 'B5', 'I4', 'G5'}
# kontroly, které čtou zdrojáky: když repo píše hlavně v jazyce, který neumí, je zelená jen zdání
READ_CODE = {'B1', 'B2', 'B4', 'B5', 'C1', 'C2', 'C4', 'G5', 'I4', 'K1', 'K2', 'K3', 'K7'}
OTHER_CODE = {'.gd', '.rs', '.c', '.h', '.cc', '.cpp', '.hpp', '.m', '.mm', '.java', '.kt', '.go', '.lua', '.rb', '.php',
              '.swift', '.dart', '.vb', '.fs', '.pas', '.r', '.jl', '.vue', '.svelte'}


def load_catalog():
    with open(CATALOG, encoding='utf-8') as h:
        return json.load(h)


def read_json(path, default):
    try:
        with open(path, encoding='utf-8') as h:
            return json.load(h)
    except (OSError, ValueError):
        return default


def _fresh(attest):
    """Atestace platí 90 dní; bez data nebo starší se nepočítají."""
    today, fresh = dt.date.today(), {}
    for k, a in attest.items():
        try:
            if (today - dt.date.fromisoformat(a['date'])).days <= ATTEST_DAYS:
                fresh[k] = a
        except (KeyError, TypeError, ValueError):
            continue                                              # vadný záznam = jako by nebyl
    return fresh


def context(root):
    project = read_json(os.path.join(root, 'project.json'), {})
    entries, bad = journal.load(root)
    return {'project': project, 'std': project.get('std') or {}, 'journal': entries, 'journal_invalid': bad,
            'attest': _fresh(read_json(os.path.join(root, '.std', 'attest.json'), {})),
            'waivers': read_json(os.path.join(root, '.std', 'waivers.json'), {}), 'eslint': None}


# ------------------------------------------------------------------ jeden standard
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


def blind_share(repo):
    """Podíl zdrojáků v jazycích, které kontroly neumějí číst (podle velikosti), a jejich přípony."""
    size = {True: 0, False: 0}
    exts = set()
    for f in repo.files:
        e = repo.ext(f)
        if repo.in_dist(f) or repo.is_vendor(f) or e not in OTHER_CODE and e not in CODE_EXT:
            continue
        size[e in OTHER_CODE] += repo.sizes[f]
        exts |= {e} & OTHER_CODE
    total = size[True] + size[False]
    return (size[True] / total if total else 0), sorted(exts)


def proof(std, repo, ctx):
    """std.proof: věc je v kódu pod jinými jmény, než kontrola hledá; doloží ji zkouška, která ji hlídá."""
    path, _, name = str((ctx['std'].get('proof') or {}).get(std['id'], '')).partition('::')
    if not path or std['check'] != 'heur':
        return None
    if not (repo.exists(path) and repo.is_test(path)):
        return {'values': {}, 'detail': [f'std.proof: {path} není zkouška v repu']}
    if name and name not in repo.text(path):
        return {'values': {}, 'detail': [f'std.proof: v {path} není {name}']}
    return {'values': {m['k']: m['soft'] for m in std['metrics']}, 'detail': [f'doloženo zkouškou {path}{" " + name if name else ""}']}


def measure(std, repo, ctx, checks, blind):
    share, exts = blind
    if std['id'] in READ_CODE and share > 0.5:
        return {'values': {}, 'detail': [f'kontrola nečte {round(100 * share)} % zdrojáků ({", ".join(exts)})']}
    given = proof(std, repo, ctx)
    if given:
        return given
    fn = checks.get(std['id'])
    try:
        return fn(repo, ctx) if fn else {'values': {}, 'na': 'kontrola chybí'}
    except Exception as ex:  # kontrola nesmí shodit audit
        return {'values': {}, 'detail': [f'chyba kontroly: {ex!r}']}


def _waived(w):
    return bool(w and str(w.get('until', '')) >= dt.date.today().isoformat() and w.get('reason'))


def evaluate(std, out, waivers, stage, type_na=None):
    r = {'id': std['id'], 'name': std['name'], 'cat': std['id'][0], 'check': std['check'],
         'tier': std['tier'][STAGES.index(stage)], 'tiers': std['tier'], 'effort': std['effort'], 'fix': std['fix'],
         'changed': std.get('changed'), 'detail': out.get('detail', []), 'metrics': []}
    r['metrics'] = [{**m, 'value': out['values'].get(m['k']), 'f': fulfil(m, out['values'].get(m['k']))} for m in std['metrics']]
    fs = [m['f'] for m in r['metrics'] if m['f'] is not None] + ([out['cap']] if out.get('cap') is not None else [])
    f = min(fs) if fs else None
    w = waivers.get(std['id'])
    if type_na or out.get('na'):
        r.update(status='na', f=None, note=type_na or out['na'])
    elif _waived(w):
        r.update(status='waived', f=f, note=f'výjimka do {w["until"]}: {w["reason"]}')
    elif f is None:
        r.update(status='unknown', f=None, gate_state='unverified')
    else:
        measured = any(x['value'] is not None for x in r['metrics'])
        r.update(status='ok' if f >= 1 else ('fail' if f <= 0 else 'part'), f=round(f, 3),
                 gate_state=('fail' if f <= 0 else ('pass' if measured else 'unverified')))
    return r


# ------------------------------------------------------------------ celek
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


def _priority(r, nxt):
    """Kolik bodů má oprava standardu: brána této etapy, zisk na jednotku úsilí, brána příští etapy; None = netřeba."""
    gap = 1 - (r['f'] or 0)
    if r['tier'] == 'G':
        return (300 if r.get('gate_state') == 'fail' else 150) + gap * 100 / r['effort']
    if r['tier'] == 'w':
        return gap * 100 / r['effort']
    return 40 + gap * 20 if r['tiers'][STAGES.index(nxt)] == 'G' else None


def recommend(results, stage, k=5):
    nxt = STAGES[min(STAGES.index(stage) + 1, 3)]
    cand = [(_priority(r, nxt), r) for r in results if r['status'] not in ('na', 'waived', 'ok')]
    cand = sorted(((round(p, 1), r) for p, r in cand if p is not None), key=lambda x: -x[0])

    def why(r):
        if r['tier'] == 'G':
            return {'fail': f'padlá brána {stage}', 'unverified': f'neověřená brána {stage}'}.get(
                r.get('gate_state'), f'brána {stage}, zatím částečně')
        return 'zvedne křivku' if r['tier'] == 'w' else f'brána {nxt}'
    return [{'id': r['id'], 'name': r['name'], 'priority': p, 'fix': r['fix'], 'effort': r['effort'], 'why_now': why(r)}
            for p, r in cand[:k]]


def _version(v):
    return tuple(int(x) for x in re.findall(r'\d+', str(v or '0'))[:3])


def ratchet(results, base, eslint=False):
    """Zhoršení proti základně. Nesrovnává čísla z jiného zdroje (ESLint × odhad) ani standard, jehož měření se od základny
    změnilo; zhoršení krytá výjimkou vrací zvlášť, aby nezakryla nová."""
    prev, trend, regs, waived = base.get('results') or {}, {}, [], []
    same_source, since = bool(base.get('eslint')) == bool(eslint), _version(base.get('std_version'))
    for r in results:
        b = prev.get(r['id'])
        if not b or b.get('f') is None or r.get('f') is None:
            continue
        if not same_source and r['id'] in ESLINT_IDS or r.get('changed') and since < _version(r['changed']):
            trend[r['id']] = '≠'
            continue
        d = r['f'] - b['f']
        trend[r['id']] = '↑' if d > 0.01 else ('↓' if d < -0.01 else '=')
        if d < -0.01:
            (waived if r['status'] == 'waived' else regs).append(f'{r["id"]} {b["f"]:.2f} → {r["f"]:.2f}')
    return regs, waived, trend


def run_check(root, stage=None, eslint=False):
    cat, ctx = load_catalog(), context(root)
    stage = stage or ctx['std'].get('stage') or ctx['project'].get('stage') or 'S1'
    typ = ctx['std'].get('type', 'app')
    tdef = cat['types'].get(typ, {})
    repo = Repo(root, ctx['std'])
    if eslint:
        import eslint_bridge
        ctx['eslint'] = eslint_bridge.run(repo, repo.source_files())
    checks, blind = DESKTOP if typ == 'desktop' else CHECKS, blind_share(repo)
    results = []
    for s in cat['standards']:
        na = f'netýká se (typ projektu: {tdef.get("name", typ)})' if s['id'] in tdef.get('na', []) else None
        out = {'values': {}} if na else measure(s, repo, ctx, checks, blind)
        results.append(evaluate(s, out, ctx['waivers'], stage, na))
    base = read_json(os.path.join(root, '.std', 'baseline.json'), {})
    regs, waived, trend = ratchet(results, base, eslint and bool((ctx['eslint'] or {}).get('ok')))
    pkg = read_json(os.path.join(root, 'package.json'), {}) or {}
    return {'std_version': cat['version'], 'date': dt.datetime.now().isoformat(timespec='minutes'),
            'root': os.path.abspath(root), 'project': ctx['project'].get('name') or os.path.basename(os.path.abspath(root)),
            'version': ctx['project'].get('version') or pkg.get('version'), 'stage': stage, 'type': typ,
            'score': score(results, cat['stages'], stage), 'results': results, 'recommend': recommend(results, stage),
            'regressions': regs, 'waived_regressions': waived, 'trend': trend, 'baseline_date': base.get('date'),
            'baseline_version': base.get('std_version'), 'categories': cat['categories'], 'stages': cat['stages'],
            'eslint': (ctx['eslint'] or {}).get('why') if eslint else 'nepoužit (--eslint)'}


def baseline(rep, eslint):
    """Obsah .std/baseline.json: s čím se bude ráčna srovnávat."""
    return {'std_version': rep['std_version'], 'date': rep['date'], 'stage': rep['stage'], 'type': rep['type'],
            'eslint': bool(eslint and str(rep.get('eslint', '')).startswith('ESLint')),
            'results': {r['id']: {'f': r['f'], 'values': {m['k']: m['value'] for m in r['metrics']}} for r in rep['results']}}
