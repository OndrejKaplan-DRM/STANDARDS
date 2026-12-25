#!/usr/bin/env python3
"""std — standardy softwarových projektů. Jen standardní knihovna Pythonu 3.9+.

  python3 std.py check  [repo] [--stage S2] [--ratchet] [--json]   audit + report
  python3 std.py accept [repo]                     uloží současný stav jako základnu (ráčna)
  python3 std.py init   [repo] [--stage S1] [--type desktop] [--shell] [--docs]   založí project.json a .std/
  python3 std.py list                              katalog standardů
  python3 std.py map    [repo]                     vygeneruje docs/MAP.md
  python3 std.py stats  [repo] [--release]         .std/stats.json (+ dist/BUILD.json se SHA-256)
  python3 std.py log    <druh> "co" [volby]        zápis do deníku (viz references/denik.md)
  python3 std.py session start "popis" | end ["shrnutí"]
  python3 std.py share  [repo]                     deník projektu spojí do STANDARDS/denik a obnoví global.md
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

import audit  # noqa: E402
import journal  # noqa: E402
import ops  # noqa: E402
import report  # noqa: E402

TYPES = ['app', 'desktop', 'library', 'tool']


def _write(path, data):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as h:
        h.write(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1))


def _project(root):
    return audit.read_json(os.path.join(root, 'project.json'), {})


def _pairs(text):
    return dict(p.split('=', 1) for p in (text or '').split(',') if '=' in p)


# ------------------------------------------------------------------ příkazy
def cmd_check(a):
    rep = audit.run_check(a.repo, a.stage, a.eslint)
    outdir = a.out or os.path.join(a.repo, '.std', 'out')
    _write(os.path.join(outdir, 'last.json'), rep)
    print(json.dumps(rep, ensure_ascii=False, indent=1) if a.json else report.text(rep))
    if not a.no_html:
        page = os.path.join(outdir, 'report.html')
        _write(page, report.html(rep))
        print(f'\nReport: {page}', file=sys.stderr if a.json else sys.stdout)
    return 1 if a.ratchet and rep['regressions'] else 0


def cmd_accept(a):
    rep = audit.run_check(a.repo, a.stage, a.eslint)
    _write(os.path.join(a.repo, '.std', 'baseline.json'), audit.baseline(rep, a.eslint))
    print(f'Základna uložena ({rep["date"]}), průměr plnění {rep["score"]["mean"]:.2f}.')


def cmd_list(a):
    print(report.catalog(audit.load_catalog()))


def cmd_init(a):
    print(ops.init(a.repo, a.stage, a.shell, a.docs, HERE, a.minimal, a.type))


def cmd_map(a):
    print(ops.make_map(a.repo))


def cmd_stats(a):
    print(json.dumps(ops.stats(a.repo, a.release), ensure_ascii=False, indent=1))


def cmd_log(a):
    project = _project(a.repo)
    fields = {'t': a.at, 'r': a.res, 'why': a.why, 'revisit': a.revisit, 'ref': a.ref, 'test': a.test, 'alt': a.alt, 'min': a.min,
              'imp': a.imp, 'conf': a.conf, 'risk': a.risk, 'n': a.n,
              'tags': [t.strip() for t in a.tags.split(',') if t.strip()] if a.tags else None}
    if a.env:
        fields['env'] = {**journal.current_env(a.repo, project), **_pairs(a.env)}
    e, notes = journal.append(a.repo, project, a.kind, a.what, **fields)
    print(f'zapsáno: {e["k"]}{" " + e["r"] if e.get("r") else ""} · {e["x"]}')
    for n in notes:
        print(f'  pozor: {n}')


def cmd_session(a):
    project = _project(a.repo)
    if a.action == 'start':
        s = journal.session_start(a.repo, a.label or 'sešna', _pairs(a.env), a.at)
        journal.append(a.repo, project, 'sess', f'start: {s["label"]}', min=0, t=a.at)
        print(f'Sešna {s["id"]} začala {s["start"]}.')
        for n in journal.lessons_for(a.label, [os.path.join(a.repo, '.std', 'lessons.md'), os.path.join(HERE, '..', 'denik', 'lessons.md')]):
            print(f'  lekce k tématu: {n}')
        return
    s = journal.session_get(a.repo)
    mins = 0
    if s.get('start'):
        mins = round((journal.now() - dt.datetime.fromisoformat(s['start'])).total_seconds() / 60)
    journal.append(a.repo, project, 'sess', f'konec: {a.label or s.get("label", "")}', min=0, why=f'trvání {mins} min')
    print(journal.digest(a.repo, project).split('\n## ')[0])
    print(f'Sešna trvala {mins} min. Výtah: .std/digest.md')
    for n in journal.session_warnings(a.repo, s, audit.load_catalog()['version']):
        print(f'  pozor: {n}')


def cmd_share(a):
    print(journal.share(a.repo, _project(a.repo), a.to or os.path.join(HERE, '..', 'denik')))


def cmd_digest(a):
    if a.glob:
        print(journal.digest_global(a.glob, a.out or os.path.join(a.glob, 'global.md')))
    else:
        print(journal.digest(a.repo, _project(a.repo)))


def cmd_waive(a):
    print(ops.waive(a.repo, a.id, a.reason, a.until))


def cmd_attest(a):
    print(ops.attest(a.repo, a.id, a.value, a.key, a.note))


# ------------------------------------------------------------------ parametry
def parser():
    ap = argparse.ArgumentParser(prog='std', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def command(name, run, positional=True, **options):
        p = sub.add_parser(name)
        p.set_defaults(run=run)
        if positional:
            p.add_argument('repo', nargs='?', default='.')
        for opt, kw in options.items():
            p.add_argument('--' + opt.replace('_', '-'), **kw)
        return p

    flag = {'action': 'store_true'}
    eslint = {**flag, 'help': 'přesná čísla z ESLintu (B2, B5, I4, G5); potřebuje node'}
    command('check', cmd_check, stage={}, ratchet=flag, json=flag, no_html=flag, out={}, eslint=eslint)
    command('accept', cmd_accept, stage={}, eslint=eslint)
    command('init', cmd_init, stage={'default': 'S1', 'choices': audit.STAGES}, shell=flag, docs=flag,
            minimal={**flag, 'help': 'jen project.json a .std/ (repa s vlastníky oblastí)'}, type={'default': 'app', 'choices': TYPES})
    command('list', cmd_list, positional=False)
    command('map', cmd_map)
    command('stats', cmd_stats, release=flag)
    text, number, here = {}, {'type': int}, {'default': '.'}
    log = command('log', cmd_log, positional=False, res={'choices': sorted(journal.RESULTS)}, why=text, revisit=text, tags=text, ref=text,
                  test={'help': 'zkouška, která to hlídá: soubor::jméno, i mimo složku test'}, alt=text, env=text, repo=here,
                  at={'help': 'kdy se to stalo (RRRR-MM-DDTHH:MM), zápis dodatečně'}, min=number, imp=number, conf=number, risk=number, n=number)
    log.add_argument('kind', choices=sorted(journal.KINDS))
    log.add_argument('what')
    ses = command('session', cmd_session, positional=False, repo=here, env=text, at={'help': 'skutečný začátek (RRRR-MM-DDTHH:MM)'})
    ses.add_argument('action', choices=['start', 'end'])
    ses.add_argument('label', nargs='?', default='')
    command('share', cmd_share, to={'help': 'složka denik/ klonu STANDARDS (výchozí: klon, ze kterého běží std.py)'})
    command('digest', cmd_digest, out=text).add_argument('--global', dest='glob')
    for name, run, extra in (('waive', cmd_waive, {'reason': {'required': True}, 'until': {'required': True}}),
                             ('attest', cmd_attest, {'key': {}, 'note': {'default': ''}})):
        p = command(name, run, positional=False, repo=here, **extra)
        p.add_argument('id')
        if name == 'attest':
            p.add_argument('value', type=float)
    return ap


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        return args.run(args) or 0
    except BrokenPipeError:                                       # std check | head: čtenář skončil dřív
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0


if __name__ == '__main__':
    sys.exit(main())
