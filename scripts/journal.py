"""Experimentální deník: zápis, kontrola, výtahy (L1 sešny, L2 projekt, L3 globálně).

Surový deník (.std/journal.jsonl) je jen přidávaný a nemaže se: místo je levné.
Výtahy jsou odvozené pohledy, přepočítají se celé za milisekundy. Drahé je jen
kurátorské psaní lekcí (.std/lessons.md); to se dělá při konci sešny nebo když
za výtahem leží 50+ nových záznamů.
"""
import collections
import datetime as dt
import glob
import json
import math
import os
import re
import unicodedata

from scan import git

KINDS = {'exp': 'pokus', 'dec': 'rozhodnutí', 'bug': 'chyba', 'win': 'osvědčený postup',
         'warn': 'varování', 'test': 'výsledek testů', 'note': 'poznámka', 'sess': 'sešna'}
RESULTS = {'ok', 'fail', 'mixed', 'open', 'dead'}
KEY_LIBS = ('three', '@dimforge/rapier3d-compat', '@dimforge/rapier3d', 'esbuild', 'vite')


def now():
    return dt.datetime.now().replace(microsecond=0)


def jpath(root):
    return os.path.join(root, '.std', 'journal.jsonl')


def load(root, path=None):
    """Vrátí (záznamy, popisy vadných řádků)."""
    p = path or jpath(root)
    entries, bad = [], []
    if not os.path.exists(p):
        return entries, bad
    with open(p, encoding='utf-8') as h:
        for n, line in enumerate(h, 1):
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                bad.append(f'řádek {n}: není JSON')
                continue
            if validate(e):
                bad.append(f'řádek {n}: {", ".join(validate(e))}')
            entries.append(e)
    return entries, bad


def validate(e):
    errs = []
    for k in ('t', 'k', 'x'):
        if not e.get(k):
            errs.append(f'chybí {k}')
    if e.get('k') and e['k'] not in KINDS:
        errs.append(f'neznámý druh {e["k"]}')
    if e.get('r') and e['r'] not in RESULTS:
        errs.append(f'neznámý výsledek {e["r"]}')
    for k in ('imp', 'conf', 'risk'):
        if k in e and not (isinstance(e[k], int) and 1 <= e[k] <= 5):
            errs.append(f'{k} mimo 1–5')
    return errs


def current_env(root, project):
    """Verze nástrojů. project.json → env smí popisovat i proměnné prostředí; do záznamu patří jen to, co vypadá jako verze."""
    env = {k: v for k, v in (project.get('env') or {}).items() if re.match(r'\s*[v^~>=<]*\d', str(v)) and len(str(v)) <= 24}
    try:
        with open(os.path.join(root, 'package.json'), encoding='utf-8') as h:
            pkg = json.load(h)
        deps = {**(pkg.get('devDependencies') or {}), **(pkg.get('dependencies') or {})}
        for lib in KEY_LIBS:
            if lib in deps:
                env[lib.split('/')[-1]] = re.sub(r'^[\^~>=<]+', '', str(deps[lib]))
    except (OSError, ValueError):
        pass
    sess = session_get(root)
    env.update(sess.get('env') or {})
    return env


# ------------------------------------------------------------------ sešny
def session_path(root):
    return os.path.join(root, '.std', 'out', 'session.json')


def session_get(root):
    try:
        with open(session_path(root), encoding='utf-8') as h:
            return json.load(h)
    except (OSError, ValueError):
        return {}


def session_start(root, label, env=None, at=None):
    os.makedirs(os.path.dirname(session_path(root)), exist_ok=True)
    start = moment(at) if at else now()
    slug = re.sub(r'[^a-z0-9]+', '-', plain(label)).strip('-')[:24] or 'sesna'
    s = {'id': f'{start:%Y-%m-%d}-{slug}', 'label': label, 'start': start.isoformat(), 'env': env or {}}
    with open(session_path(root), 'w', encoding='utf-8') as h:
        json.dump(s, h, ensure_ascii=False)
    return s


def moment(text):
    """Čas zadaný ručně (--at): RRRR-MM-DDTHH:MM."""
    try:
        return dt.datetime.fromisoformat(text).replace(microsecond=0, tzinfo=None)
    except ValueError:
        raise SystemExit(f'--at čeká RRRR-MM-DDTHH:MM, dostal {text!r}') from None


def plain(text):
    """Malá písmena bez diakritiky."""
    return ''.join(c for c in unicodedata.normalize('NFD', text.lower()) if not unicodedata.combining(c))


def _remarks(e, what):
    """Co záznamu chybí, aby byl k něčemu: řekne se hned při zápisu, ne až při auditu."""
    out = []
    if len(what) > 200:
        out.append(f'text zkrácen na 200 znaků (měl {len(what)}), podrobnosti patří do --why')
    if e['k'] == 'bug' and not (e.get('test') or e.get('ref')):
        out.append('chyba bez zkoušky: doplň --test soubor::jméno, jinak ji G3 počítá jako nehlídanou')
    if e.get('r') in ('fail', 'dead') and not e.get('revisit'):
        out.append('neúspěch bez podmínky: doplň --revisit, kdy to zkusit znovu (verze, prostředí, datum)')
    if e['k'] == 'dec' and not e.get('why'):
        out.append('rozhodnutí bez důvodu: doplň --why')
    return out


def append(root, project, kind, what, **kw):
    """Přidá záznam; doplní čas, sešnu, projekt, prostředí a cenu v minutách. Vrátí (záznam, připomínky)."""
    os.makedirs(os.path.join(root, '.std'), exist_ok=True)
    entries, _ = load(root)
    sess = session_get(root)
    e = {'t': now().isoformat(), 'p': project.get('id') or project.get('name') or os.path.basename(root),
         's': sess.get('id', f'{now():%Y-%m-%d}'), 'k': kind, 'x': what[:200]}
    for k, v in kw.items():
        if v not in (None, '', [], {}):
            e[k] = v
    if kw.get('t'):                                               # dodatečný zápis: cena se neodhaduje a pozná se podle štítku
        e['t'] = moment(kw['t']).isoformat()
        e.setdefault('min', 0)
        if kind != 'sess':
            e['tags'] = list(e.get('tags', [])) + ['zpetne']
    if 'min' not in e:
        prev = [x for x in entries if x.get('s') == e['s']]
        ref = prev[-1]['t'] if prev else sess.get('start')
        if ref:
            try:
                e['min'] = max(0, min(240, round((now() - dt.datetime.fromisoformat(ref)).total_seconds() / 60)))
            except ValueError:
                pass
    if kind in ('exp', 'test', 'bug') or e.get('r') in ('fail', 'dead'):
        e.setdefault('env', current_env(root, project))
    errs = validate(e)
    if errs:
        raise SystemExit('záznam odmítnut: ' + '; '.join(errs))
    with open(jpath(root), 'a', encoding='utf-8') as h:
        h.write(json.dumps(e, ensure_ascii=False, separators=(',', ':')) + '\n')
    return e, _remarks(e, what)


# ------------------------------------------------------------------ začátek a konec sešny
def lessons_for(label, files, limit=5):
    """Lekce, které se týkají tématu sešny: shoda začátků slov (čeština skloňuje), nejvíc shod napřed."""
    def stems(text):
        return {w[:5] for w in re.findall(r'[a-z0-9]{4,}', plain(text))}
    want, found = stems(label or ''), []
    for f in files:
        if want and os.path.exists(f):
            with open(f, encoding='utf-8') as h:
                found += [(len(want & stems(x)), x.strip()[2:260]) for x in h if x.startswith('- ')]
    return [x for n, x in sorted(found, key=lambda p: -p[0])[:limit] if n >= min(2, len(want))]


def _silence(root, times):
    """Nejdelší doba mezi dvěma záznamy, během které přibyly commity: deník psaný zpětně není deník."""
    log = git(root, 'log', f'--since={times[0].isoformat()}', '--format=%cd', '--date=format-local:%Y-%m-%dT%H:%M:%S')
    commits = [dt.datetime.fromisoformat(x) for x in (log or '').split('\n') if x]
    gaps = [(b - a, a, sum(a < c < b for c in commits)) for a, b in zip(times, times[1:] + [now()])]
    return max((g for g in gaps if g[2]), default=(dt.timedelta(0), times[0], 0))


def session_warnings(root, sess, version):
    """Co před koncem sešny ještě chybí."""
    out = []
    mine = [e for e in load(root)[0] if e.get('s') == sess.get('id') and 'zpetne' not in e.get('tags', [])]
    if not sess.get('start'):
        out.append('sešna nebyla začatá (std session start), čas a sešna záznamů jsou odhad')
    elif not [e for e in mine if e['k'] != 'sess']:
        out.append('v sešně není jediný záznam: co se rozhodlo, co nevyšlo, jaká byla příčina chyby?')
    if mine:
        gap, since, n = _silence(root, sorted(dt.datetime.fromisoformat(e['t']) for e in mine))
        if gap > dt.timedelta(minutes=90):
            out.append(f'deník mlčel {round(gap.total_seconds() / 60)} min od {since:%H:%M}, commitů mezitím {n}')
    lessons = os.path.join(root, '.std', 'lessons.md')
    if os.path.exists(lessons):
        with open(lessons, encoding='utf-8') as h:
            n = sum(1 for x in h if x.strip())
        if n > 40:
            out.append(f'.std/lessons.md má {n} řádků, mez je 40: sloučit nebo vyřadit')
    try:
        with open(os.path.join(root, '.std', 'baseline.json'), encoding='utf-8') as h:
            base = json.load(h)
    except (OSError, ValueError):
        base = {}
    if base.get('std_version') != version:
        out.append(f'základna ráčny je z verze {base.get("std_version", "žádné")}, nástroj má {version}: std check a std accept')
    return out


def share(root, project, denik):
    """Deník projektu přidá do společného deníku (spojením řádků, ne přepsáním) a obnoví výtah přes projekty."""
    folder = os.path.join(denik, 'journal')
    if not os.path.isdir(folder):
        raise SystemExit(f'{folder} neexistuje: spusť std.py z klonu STANDARDS, nebo dej --to <STANDARDS>/denik')

    def lines(path):
        if not os.path.exists(path):
            return []
        with open(path, encoding='utf-8') as h:
            return [x.rstrip('\n') for x in h if x.strip()]
    mine = lines(jpath(root))
    others = [f for f in sorted(os.listdir(folder)) if f.endswith('.jsonl')]
    known = next((f for f in others if set(mine) & set(lines(os.path.join(folder, f)))), None)
    target = os.path.join(folder, known or f'{project.get("id") or os.path.basename(os.path.abspath(root))}.jsonl')
    old = lines(target)
    merged = list(dict.fromkeys(old + mine))
    with open(target, 'w', encoding='utf-8') as h:
        h.write('\n'.join(merged) + '\n')
    digest_global(folder, os.path.join(denik, 'global.md'))
    return (f'{os.path.basename(target)}: {len(old)} → {len(merged)} záznamů, global.md obnovený. '
            'Zbývá ve STANDARDS: git pull --rebase, commit, push.')


# ------------------------------------------------------------------ výtahy
def _age_days(e, today):
    try:
        return max(0.0, (today - dt.datetime.fromisoformat(e['t'])).total_seconds() / 86400)
    except (KeyError, ValueError):
        return 0.0


def weight(e, today):
    """Váha vzpomínky: důležitost × cena × vyhasínání. Silné vzpomínky nevyhasnou pod práh."""
    imp = e.get('imp', 2)
    cost = 1 + math.log1p(e.get('min', 0) * e.get('n', 1)) / 2
    decay = 0.5 ** (_age_days(e, today) / 120)
    floor = {5: 1.0, 4: 0.6}.get(imp, 0.0)
    surprise = 1.3 if e.get('r') in ('fail', 'dead') else 1.0
    return imp * cost * max(decay, floor) * surprise


def _ver(s):
    return tuple(int(x) for x in re.findall(r'\d+', str(s))[:3])


def revisit_due(e, env, today):
    """Má se slepá ulička znovu zvážit? Datum prošlo, nebo se prostředí změnilo."""
    rv = str(e.get('revisit', '')).strip()
    if not rv:
        return None
    reasons = []
    envtxt = ' '.join(f'{k}={v}' for k, v in env.items()).lower()
    for tok in re.split(r'[|,;]', rv):
        tok = tok.strip()
        if not tok:
            continue
        m = re.fullmatch(r'(\d{4}-\d{2}(?:-\d{2})?)', tok)
        if m:
            if m.group(1) <= today.date().isoformat()[:len(m.group(1))]:
                reasons.append(f'termín {tok} nastal')
            continue
        m = re.fullmatch(r'([\w@/.-]+)\s*(>=|>|<=|<|==)\s*([\d.]+)', tok)
        if m:
            lib, op, ver = m.groups()
            cur = env.get(lib) or env.get(lib.split('/')[-1])
            if cur:
                a, b = _ver(cur), _ver(ver)
                ok = {'>=': a >= b, '>': a > b, '<=': a <= b, '<': a < b, '==': a == b}[op]
                if ok:
                    reasons.append(f'{lib} je teď {cur}')
            continue
        old = ' '.join(f'{k}={v}' for k, v in (e.get('env') or {}).items()).lower()
        if tok.lower() in envtxt and tok.lower() not in old:
            reasons.append(f'v prostředí je nově {tok}')
    return ', '.join(reasons) or None


def _line(e):
    bits = [f'[{e.get("t", "")[:10]}] {KINDS.get(e.get("k"), e.get("k"))}: {e.get("x", "")}']
    if e.get('r'):
        bits.append(f'→ {e["r"]}')
    if e.get('why'):
        bits.append(f'— {e["why"][:160]}')
    if e.get('min'):
        bits.append(f'({e["min"]} min{" ×" + str(e["n"]) if e.get("n", 1) > 1 else ""})')
    return ' '.join(bits)


def digest(root, project, entries=None, limit=8):
    """Vygeneruje .std/digest.md a .std/digest.json. Vrací text výtahu."""
    if entries is None:
        entries, _ = load(root)
    today = now()
    env = current_env(root, project)
    ranked = sorted(entries, key=lambda e: weight(e, today), reverse=True)
    warn = [e for e in ranked if e.get('k') == 'warn' or e.get('r') in ('fail', 'dead') and e.get('imp', 2) >= 3]
    wins = [e for e in ranked if e.get('k') == 'win' or (e.get('r') == 'ok' and e.get('conf', 3) >= 4)]
    dead = [e for e in entries if e.get('r') in ('fail', 'dead')]
    due = [(e, revisit_due(e, env, today)) for e in dead]
    due = [(e, why) for e, why in due if why]
    opened = [e for e in entries if e.get('r') == 'open']
    decs = [e for e in entries if e.get('k') == 'dec'][-limit:]
    sess = collections.OrderedDict()
    for e in entries:
        s = sess.setdefault(e.get('s', '?'), {'n': 0, 'min': 0, 'fail': 0, 'k': collections.Counter()})
        s['n'] += 1
        s['min'] += e.get('min', 0) * e.get('n', 1) if e.get('k') != 'sess' else 0
        s['fail'] += 1 if e.get('r') in ('fail', 'dead') else 0
        s['k'][e.get('k')] += 1
    tags = collections.Counter()
    tag_cost = collections.Counter()
    for e in entries:
        for t in e.get('tags', []):
            tags[t] += 1
            tag_cost[t] += e.get('min', 0)
    total_min = sum(s['min'] for s in sess.values())
    fail_min = sum(e.get('min', 0) for e in dead)
    out = [f'# Výtah deníku — {project.get("name") or os.path.basename(root)}',
           '', f'GENERATED by std digest {today:%Y-%m-%d %H:%M}. Neupravovat ručně; lekce piš do .std/lessons.md.', '',
           f'Záznamů {len(entries)}, sešen {len(sess)}, zaznamenaný čas {total_min} min, '
           f'z toho neúspěchy {fail_min} min ({round(100 * fail_min / total_min) if total_min else 0} %).', '']

    def sect(title, items, fmt=_line):
        if items:
            out.append(f'## {title}')
            out.extend(f'- {fmt(x)}' for x in items[:limit])
            out.append('')

    sect('Varování (nejtěžší vzpomínky)', warn)
    sect('Znovu zvážit (podmínka slepé uličky se změnila)', due, lambda p: f'{_line(p[0])} ⟶ {p[1]}')
    sect('Osvědčené postupy', wins)
    sect('Otevřené pokusy', opened)
    sect('Poslední rozhodnutí', list(reversed(decs)))
    if tags:
        out.append('## Témata podle ceny')
        out.extend(f'- {t}: {n}× / {tag_cost[t]} min' for t, n in
                   sorted(tags.items(), key=lambda kv: tag_cost[kv[0]], reverse=True)[:limit])
        out.append('')
    out.append('## Sešny (L1)')
    for sid, s in list(sess.items())[-limit:]:
        kinds = ', '.join(f'{KINDS.get(k, k)} {n}' for k, n in s['k'].most_common(4))
        out.append(f'- {sid}: {s["n"]} záznamů, {s["min"]} min, neúspěchů {s["fail"]} ({kinds})')
    text = '\n'.join(out) + '\n'
    os.makedirs(os.path.join(root, '.std'), exist_ok=True)
    with open(os.path.join(root, '.std', 'digest.md'), 'w', encoding='utf-8') as h:
        h.write(text)
    with open(os.path.join(root, '.std', 'digest.json'), 'w', encoding='utf-8') as h:
        json.dump({'entries': len(entries), 'generated': today.isoformat(), 'sessions': len(sess),
                   'minutes': total_min, 'revisit_due': len(due)}, h, ensure_ascii=False)
    return text


def digest_global(src_dir, out_path, limit=12):
    """L3: přes všechny projekty. Témata, která selhala ve 2+ projektech, a nejtěžší vzpomínky."""
    today = now()
    files = glob.glob(os.path.join(src_dir, '**', '*.jsonl'), recursive=True)
    allx = []
    for f in files:
        es, _ = load(None, f)
        for e in es:
            e.setdefault('p', os.path.splitext(os.path.basename(f))[0])
        allx += es
    by_tag = collections.defaultdict(set)
    for e in allx:
        if e.get('r') in ('fail', 'dead') or e.get('k') == 'warn':
            for t in e.get('tags', []):
                by_tag[t].add(e['p'])
    cross = sorted(((len(p), t, sorted(p)) for t, p in by_tag.items() if len(p) >= 2), reverse=True)
    top = sorted(allx, key=lambda e: weight(e, today), reverse=True)[:limit]
    per = collections.Counter(e['p'] for e in allx)
    out = ['# Globální výtah (L3) přes projekty', '',
           f'GENERATED by std digest --global {today:%Y-%m-%d}. Projektů {len(per)}, záznamů {len(allx)}.', '',
           '## Opakované problémy napříč projekty']
    out += [f'- {t}: {n} projekty ({", ".join(p)})' for n, t, p in cross[:limit]] or ['- zatím žádné']
    out += ['', '## Nejtěžší vzpomínky'] + [f'- ({e["p"]}) {_line(e)}' for e in top]
    out += ['', '## Projekty'] + [f'- {p}: {n} záznamů' for p, n in per.most_common()]
    text = '\n'.join(out) + '\n'
    with open(out_path, 'w', encoding='utf-8') as h:
        h.write(text)
    return text
