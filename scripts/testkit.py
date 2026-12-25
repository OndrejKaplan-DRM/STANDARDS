"""Pomůcky samotestu: spuštění std, zápis souboru do zkušebního repa a vyhodnocení."""
import json
import os
import subprocess
import sys

STD = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'std.py')]
fails = []


def run(*args, cwd=None):
    return subprocess.run(STD + list(args), capture_output=True, text=True, cwd=cwd)


def expect(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f' — {info}' if info and not cond else ''))
    if not cond:
        fails.append(name)


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as h:
        h.write(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False))


class Audit:
    """Výsledek std check --json: val('K1', 'unknown_api'), f('D6'), det('K3')."""

    def __init__(self, root, *args):
        p = run('check', root, '--json', '--no-html', *args)
        self.code, self.rep = p.returncode, json.loads(p.stdout)
        self.by = {r['id']: r for r in self.rep['results']}

    def val(self, sid, key):
        return next(m['value'] for m in self.by[sid]['metrics'] if m['k'] == key)

    def f(self, sid):
        return self.by[sid]['f']

    def det(self, sid):
        return ' | '.join(self.by[sid]['detail'])
