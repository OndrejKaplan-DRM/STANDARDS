#!/usr/bin/env python3
"""Samotest nástroje std: postaví v dočasné složce repo s nastraženými chybami a ověří, že je audit najde,
a že deník, výtah, výjimky, atestace a ráčna fungují. Spuštění: python3 scripts/selftest.py"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STD = [sys.executable, os.path.join(HERE, 'std.py')]
fails = []


def run(*args, cwd=None):
    p = subprocess.run(STD + list(args), capture_output=True, text=True, cwd=cwd)
    if p.returncode not in (0, 1):
        print(p.stdout, p.stderr)
    return p


def expect(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f' — {info}' if info and not cond else ''))
    if not cond:
        fails.append(name)


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as h:
        h.write(text)


def build_fixture(root):
    big_fn = 'export function huge(){\n' + ''.join(f'  let a{i} = {i};\n' for i in range(300)) + '}\n'
    write(root, 'src/game.js', "import { util } from './util.js';\n"
          "window.score = 0; window.level = 1; window.player = {};\n"
          "localStorage.setItem('x', '1');\n"
          "const g = 9.81; const tilt = 23.4393 * 2;\n"
          "function rad(d){ return d * 3.14159 / 180; }\n"
          "const geo = new THREE.BoxGeometry(1,1,1);\n"
          "addEventListener('keydown', e => { if (e.key === 'F5') {} });\n"
          "requestAnimationFrame(function loop(t){ requestAnimationFrame(loop); });\n"
          "const r = new THREE.WebGLRenderer();\n"
          "el.innerHTML = `<b>${name}</b>`; eval('1');\n" + big_fn)
    write(root, 'src/util.js', "import { x } from './game.js';\nexport const util = 1; const k = 9.81 * 23.4393;\n"
          "addEventListener('keydown', e => e.code === 'KeyW');\n" + '\n'.join(f'// line {i}' for i in range(1700)))
    write(root, 'src/old/game_old.js', 'export const a = 1;\n')
    write(root, 'src/commented.js', '\n'.join(['// const a = 1;', '// if (x) {', '//   y = 2;', '// }',
                                                '// foo(bar);', '// return a;', '// let z = 3;']) + '\nexport const q = 1;\n')
    write(root, 'config.js', 'const KEY = "' + 'gh' + 'p_' + 'A' * 36 + '";\n')
    write(root, 'dist/index.html', '<script src="https://cdn.example.com/three.js"></script>')
    write(root, 'package.json', json.dumps({'name': 'fixture', 'version': '1.0', 'dependencies': {'three': '^0.187.0'}}))
    write(root, '.DS_Store', 'x')
    subprocess.run(['git', 'init', '-q'], cwd=root)
    subprocess.run(['git', 'add', '-A'], cwd=root)
    subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'init'], cwd=root)


def clean_project():
    """Projekt založený přes init --shell --docs nesmí mít falešné nálezy ze std souborů."""
    with tempfile.TemporaryDirectory() as root:
        write(root, 'src/main.js', "import { createKeymap, createSettings, createDisposer, makeLoop } from './std/std-core.js';\n"
              "import { mountShell } from './std/std-shell.js';\n"
              "const keymap = createKeymap({ skok: { keys: ['Space'] } });\n"
              "const settings = createSettings({ schema: {} });\nmountShell({ settings, keymap });\n")
        subprocess.run(['git', 'init', '-q'], cwd=root)
        run('init', root, '--stage', 'S2', '--shell', '--docs')
        rep = json.loads(run('check', root, '--json', '--no-html').stdout)
        R = {r['id']: r for r in rep['results']}
        val = lambda i, k: next(m['value'] for m in R[i]['metrics'] if m['k'] == k)
        expect('čistý projekt: E1 panel 5/5', val('E1', 'panel_features') == 5)
        expect('čistý projekt: E2 bez falešných rezervovaných kláves', val('E2', 'reserved_keys') == 0 and val('E2', 'key_scatter_files') == 0,
               (val('E2', 'reserved_keys'), val('E2', 'key_scatter_files')))
        expect('čistý projekt: C3, C4, D1, I4 bez nálezů', val('C3', 'unguarded_storage') in (0, None) and val('C4', 'globals') <= 2
               and val('D1', 'unreleased_kinds') == 0 and val('I4', 'unsafe_score') == 0,
               [val('C3', 'unguarded_storage'), val('C4', 'globals'), val('D1', 'unreleased_kinds'), val('I4', 'unsafe_score')])
        expect('čistý projekt: H5 docs 4+ z 5', val('H5', 'docs_items') >= 4, val('H5', 'docs_items'))
        os.remove(os.path.join(root, 'src', 'main.js'))
        write(root, 'src/main.js', 'const r = new THREE.WebGLRenderer();\n')
        rep = json.loads(run('check', root, '--json', '--no-html').stdout)
        R = {r['id']: r for r in rep['results']}
        expect('jen kopie std-core/std-shell bez volání nedává body za panel ani kontrolu startu',
               R['E1']['f'] == 0 and R['G4']['f'] == 0, (R['E1']['f'], R['G4']['f']))


def main():
    with tempfile.TemporaryDirectory() as root:
        build_fixture(root)
        p = run('check', root, '--stage', 'S2', '--json', '--no-html')
        rep = json.loads(p.stdout)
        R = {r['id']: r for r in rep['results']}
        st = lambda i: R[i]['status']
        val = lambda i, k: next(m['value'] for m in R[i]['metrics'] if m['k'] == k)
        expect('A1 najde verzovaný dist/', val('A1', 'dist_tracked') == 1)
        expect('A2 najde kopii (old/, _old)', val('A2', 'copies') >= 1)
        expect('A5 najde .DS_Store a chybějící lockfile/.gitignore', val('A5', 'junk') >= 2, val('A5', 'junk'))
        expect('B1 najde soubor nad 1500 řádků', val('B1', 'max_lines') > 1500)
        expect('B2 najde funkci nad 250 řádků', val('B2', 'max_fn_lines') > 250, val('B2', 'max_fn_lines'))
        expect('B4 najde cyklus game ↔ util', val('B4', 'cycle_modules') == 2)
        expect('B5 najde zakomentovaný blok', val('B5', 'commented_blocks') == 1)
        expect('C1 bez schématu', val('C1', 'no_schema') == 1)
        expect('C2 najde 9.81 a 23.4393 ve 2 souborech a ruční π', val('C2', 'shared_literals') >= 2 and val('C2', 'pi_literals') >= 1,
               (val('C2', 'shared_literals'), val('C2', 'pi_literals')))
        expect('C3 najde úložiště mimo try', val('C3', 'unguarded_storage') >= 1)
        expect('C4 najde 3 globály', val('C4', 'globals') == 3)
        expect('C5 najde token a brána padne', st('C5') == 'fail' and 'C5' in rep['score']['gate_fail'])
        expect('D1 najde geometrii bez dispose', val('D1', 'unreleased_kinds') >= 1)
        expect('D4 WebGL bez obsluhy ztráty kontextu', val('D4', 'ctx_lost_missing') == 1)
        expect('E2 najde rozházené klávesy a F5', val('E2', 'key_scatter_files') == 2 and val('E2', 'reserved_keys') >= 1)
        expect('I3 najde CDN bez integrity a chybějící lockfile', val('I3', 'dep_problems') >= 2)
        expect('I4 najde eval', val('I4', 'unsafe_score') >= 1)
        expect('verdikt S2 nesplněn', rep['score']['met'] is False)
        expect('doporučení začíná padlou bránou', rep['recommend'][0]['why_now'].startswith('padlá brána'))

        # deník, výtah, podmíněný neúspěch, výjimka, atestace, ráčna
        run('init', root, '--stage', 'S2')
        expect('init vytvořil project.json a .std/', os.path.exists(os.path.join(root, 'project.json')) and
               os.path.exists(os.path.join(root, '.std', 'journal.jsonl')))
        run('session', 'start', 'samotest', '--repo', root)
        run('log', 'exp', 'Instancing částic', '--res', 'fail', '--why', 'pád ve Firefoxu', '--revisit', 'firefox|2020-01',
            '--tags', 'perf', '--imp', '4', '--repo', root)
        run('log', 'dec', 'Rapier místo cannon', '--why', 'výkon', '--alt', 'cannon-es', '--repo', root)
        run('log', 'bug', 'NaN ve fyzice', '--ref', 'test/t_nan.mjs', '--repo', root)
        bad = run('log', 'exp', 'x', '--imp', '9', '--repo', root)
        expect('deník odmítne imp mimo 1–5', bad.returncode != 0)
        run('session', 'end', 'hotovo', '--repo', root)
        dg = open(os.path.join(root, '.std', 'digest.md'), encoding='utf-8').read()
        expect('výtah má Varování a Znovu zvážit (termín prošel)', 'Varování' in dg and 'Znovu zvážit' in dg and 'termín' in dg)
        run('waive', 'B1', '--reason', 'rozdělím v iteraci 9', '--until', '2099-01-01', '--repo', root)
        run('attest', 'F2', '28.5', '--note', 'T460 Chrome', '--repo', root)
        rep2 = json.loads(run('check', root, '--json', '--no-html').stdout)
        R2 = {r['id']: r for r in rep2['results']}
        expect('výjimka B1 platí', R2['B1']['status'] == 'waived')
        expect('atestace F2 se počítá', R2['F2']['f'] is not None and R2['F2']['f'] > 0.9, R2['F2'])
        expect('J1 deník platný', R2['J1']['f'] == 1.0)
        expect('J2 neúspěch má podmínku', R2['J2']['f'] == 1.0)
        expect('G3 chyba má test', R2['G3']['f'] == 1.0)
        run('accept', root)
        write(root, 'src/more.js', 'window.a1=1;window.a2=2;window.a3=3;window.a4=4;window.a5=5;\n')
        pr = run('check', root, '--ratchet', '--no-html')
        expect('ráčna zachytí regresi (C4) a vrátí 1', pr.returncode == 1 and 'C4' in pr.stdout, pr.stdout[-300:])
        m = run('map', root)
        expect('std map vytvoří docs/MAP.md', os.path.exists(os.path.join(root, 'docs', 'MAP.md')), m.stdout)
        s = json.loads(run('stats', root).stdout)
        expect('stats: tokeny jako neznámé, ne odhad', s['ai'].get('tokens') == 'neznámé' and s['journal_entries'] >= 5, s)
    clean_project()
    print(f'\n{"VŠE PROŠLO" if not fails else "SELHALO: " + ", ".join(fails)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
