"""Pomocné příkazy std: init, map, stats, waive, attest. Nikdy nepřepisují existující soubory."""
import datetime as dt
import hashlib
import json
import os
import re
import shutil

import journal
from scan import Repo, git

GITIGNORE = ['node_modules/', '.DS_Store', 'Thumbs.db', '*.log', '.env', '.env.*', '__pycache__/']


def _rj(path, default):
    try:
        with open(path, encoding='utf-8') as h:
            return json.load(h)
    except (OSError, ValueError):
        return default


def _wj(path, data):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as h:
        json.dump(data, h, ensure_ascii=False, indent=2)
        h.write('\n')


def _copy_if_missing(src, dst, done):
    if os.path.exists(dst):
        done.append(f'ponechán {os.path.relpath(dst)}')
        return
    os.makedirs(os.path.dirname(dst) or '.', exist_ok=True)
    shutil.copyfile(src, dst)
    done.append(f'vytvořen {os.path.relpath(dst)}')


def _human(name):
    """Autor je člověk; v sandboxu bývá v gitu nastavená AI."""
    return '' if re.search(r'(?i)claude|anthropic|copilot|\bbot\b', name or '') else name or ''


def init(root, stage, shell, docs, here, minimal=False, ptype='app'):
    done = []
    tpl = os.path.join(here, '..', 'templates')
    pj_path = os.path.join(root, 'project.json')
    pkg = _rj(os.path.join(root, 'package.json'), {})
    if not os.path.exists(pj_path):
        pj = {'name': pkg.get('name') or os.path.basename(os.path.abspath(root)),
              'id': re.sub(r'[^a-z0-9]+', '-', (pkg.get('name') or os.path.basename(os.path.abspath(root))).lower()).strip('-'),
              'stage': stage,
              'author': _human(git(root, 'config', 'user.name')),
              'repo': git(root, 'remote', 'get-url', 'origin') or '',
              'distribution': 'private',
              'ai': {'tools': ['Claude'], 'models': [], 'tokens': 'neznámé'},
              'env': {},
              'profiles': {},
              'budgets': {},
              'std': {'stage': stage, 'type': ptype, 'std_version': _rj(os.path.join(here, '..', 'standards.json'), {}).get('version')}}
        if not pkg.get('version'):
            pj['version'] = '0.1.0'
        _wj(pj_path, pj)
        have = {**pkg, **pj}
        miss = [k for k in ('author', 'license') if not have.get(k)] + ['ai.models', 'profiles']
        done.append(f'vytvořen project.json (doplň: {", ".join(miss)}; co je v package.json, se nekopíruje)')
    else:
        done.append('project.json už existuje')
    for name, default in (('waivers.json', {}), ('attest.json', {})):
        p = os.path.join(root, '.std', name)
        if not os.path.exists(p):
            _wj(p, default)
            done.append(f'vytvořen .std/{name}')
    jp = journal.jpath(root)
    if not os.path.exists(jp):
        open(jp, 'a', encoding='utf-8').close()
        done.append('vytvořen .std/journal.jsonl')
    sga = os.path.join(root, '.std', '.gitattributes')
    if not os.path.exists(sga):
        with open(sga, 'w', encoding='utf-8') as h:
            h.write('# deník je jen přidávaný: souběžné větve se slučují spojením řádků, bez konfliktu\njournal.jsonl merge=union\n')
        done.append('vytvořen .std/.gitattributes (journal.jsonl merge=union)')
    sgi = os.path.join(root, '.std', '.gitignore')
    if not os.path.exists(sgi):
        with open(sgi, 'w', encoding='utf-8') as h:
            h.write('out/\n')
        done.append('vytvořen .std/.gitignore (výstupy auditu se neverzují)')
    if minimal:
        return '\n'.join(done + ['--minimal: kořenový .gitignore ani jiné soubory repa se nemění'])
    gi = os.path.join(root, '.gitignore')
    have = open(gi, encoding='utf-8').read().split('\n') if os.path.exists(gi) else []
    add = [x for x in GITIGNORE if x not in have]
    if add:
        with open(gi, 'a', encoding='utf-8') as h:
            h.write(('\n' if have and have[-1] else '') + '# std\n' + '\n'.join(add) + '\n')
        done.append(f'.gitignore: přidáno {", ".join(add)}')
    if shell:
        base = 'src/std' if os.path.isdir(os.path.join(root, 'src')) else 'std'
        for f in ('std-core.js', 'std-shell.js'):
            _copy_if_missing(os.path.join(tpl, f), os.path.join(root, base, f), done)
    if docs:
        for f in ('README.md', 'CLAUDE.md', 'CHANGELOG.md'):
            _copy_if_missing(os.path.join(tpl, f), os.path.join(root, f), done)
        _copy_if_missing(os.path.join(tpl, 'credits.json'), os.path.join(root, 'credits.json'), done)
    return '\n'.join(done)


def _purpose(text):
    for line in text.split('\n')[:8]:
        s = re.sub(r'</?summary>', '', line).strip()
        doc = re.match(r'^[rRbBuU]?(?:"""|\'\'\')\s*(\S.{3,}?)\s*(?:"""|\'\'\')?$', s)     # dokumentační řetězec Pythonu
        if doc:
            return doc.group(1)[:110]
        m = re.match(r'^(?://+|/\*+|\*|#(?!!)|<!--)\s*(.+?)\s*(?:\*/|-->)?$', s)
        if m and len(m.group(1)) > 3 and not m.group(1).startswith(('eslint', '@ts-', 'GENERATED')):
            return m.group(1)[:110]
    return '—'


def make_map(root):
    repo = Repo(root)
    src = [f for f in repo.source_files() if not repo.is_test(f)]
    by_dir = {}
    for f in src:
        by_dir.setdefault(os.path.dirname(f) or '.', []).append(f)
    out = ['# Mapa projektu', '', f'GENERATED by std map {dt.date.today()}. Účel souboru se bere z komentáře '
           'na prvních řádcích souboru; uprav ho tam, ne tady.', '']
    for d in sorted(by_dir):
        out += [f'## {d}/', '', '| soubor | řádků | účel |', '|---|---:|---|']
        for f in sorted(by_dir[d]):
            t = repo.text(f)
            out.append(f'| `{os.path.basename(f)}` | {t.count(chr(10)) + 1} | {_purpose(t)} |')
        out.append('')
    tests = [f for f in repo.source_files() if repo.is_test(f)]
    if tests:
        out += ['## Testy', '', ', '.join(f'`{t}`' for t in sorted(tests)[:60]), '']
    path = os.path.join(root, 'docs', 'MAP.md')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as h:
        h.write('\n'.join(out))
    return f'docs/MAP.md: {len(src)} souborů v {len(by_dir)} složkách'


def stats(root, release=False):
    project = _rj(os.path.join(root, 'project.json'), {})
    pkg = _rj(os.path.join(root, 'package.json'), {})
    entries, _ = journal.load(root)
    sessions = {e.get('s') for e in entries if e.get('s')}
    shallow = git(root, 'rev-parse', '--is-shallow-repository') == 'true'
    first = git(root, 'log', '--reverse', '--format=%cI')
    repo = Repo(root)
    rep = pkg.get('repository')
    repo_url = project.get('repo') or (rep.get('url') if isinstance(rep, dict) else rep)
    s = {'name': project.get('name') or pkg.get('name'), 'version': project.get('version') or pkg.get('version'),
         'build_date': dt.datetime.now().isoformat(timespec='minutes'),
         'commit': git(root, 'rev-parse', '--short', 'HEAD') or None,
         'commits': int(git(root, 'rev-list', '--count', 'HEAD') or 0) or None,
         'first_commit': first.split('\n')[0] if first else None,
         'last_commit': git(root, 'log', '-1', '--format=%cI') or None,
         'history_complete': not shallow,
         'sessions': len(sessions) or None, 'journal_entries': len(entries),
         'minutes_logged': sum(e.get('min', 0) * e.get('n', 1) for e in entries if e.get('k') != 'sess'),
         'tests': sum(1 for f in repo.files if repo.is_test(f)),
         'ai': project.get('ai') or {}, 'author': project.get('author') or pkg.get('author'),
         'repo': repo_url,
         'license': project.get('license') or pkg.get('license'),
         'note': 'Údaje, které nejde zjistit (tokeny, přesný čas modelu), jsou "neznámé"; nic se neodhaduje.'}
    if shallow:
        s['commits'] = None
        s['first_commit'] = None
    _wj(os.path.join(root, '.std', 'stats.json'), s)
    if release:
        dist = os.path.join(root, 'dist')
        files = {}
        if os.path.isdir(dist):
            for base, _, fs in os.walk(dist):
                for x in sorted(fs):
                    if x == 'BUILD.json':
                        continue
                    p = os.path.join(base, x)
                    with open(p, 'rb') as h:
                        files[os.path.relpath(p, dist).replace(os.sep, '/')] = hashlib.sha256(h.read()).hexdigest()
            _wj(os.path.join(dist, 'BUILD.json'), {**{k: s[k] for k in ('name', 'version', 'commit', 'build_date')},
                                                   'official_url': project.get('url', ''), 'sha256': files})
            s['release_files'] = len(files)
    return s


def waive(root, sid, reason, until):
    dt.date.fromisoformat(until)
    p = os.path.join(root, '.std', 'waivers.json')
    w = _rj(p, {})
    w[sid] = {'reason': reason, 'until': until, 'date': dt.date.today().isoformat()}
    _wj(p, w)
    return f'Výjimka {sid} do {until}: {reason}'


def attest(root, sid, value, key, note):
    p = os.path.join(root, '.std', 'attest.json')
    a = _rj(p, {})
    if key:
        prev = a.get(sid, {}).get('value')
        val = prev if isinstance(prev, dict) else {}
        val[key] = value
    else:
        val = value
    a[sid] = {'value': val, 'date': dt.date.today().isoformat(), 'note': note}
    _wj(p, a)
    return f'Atestace {sid} = {val} ({note})'
