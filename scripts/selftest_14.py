"""Samotest verze 1.4: Python, C#, pravdivost, typ desktop, ráčna mezi verzemi a deník."""
import datetime as dt
import json
import os
import subprocess
import tempfile

from testkit import Audit, expect, run, write

APP = """import json
import os
import optional_pkg_xyz
import util
from PIL import Image
from PySide6.QtGui import QShortcut
_state = None


class Base:
    def paint(self):
        raise NotImplementedError


class Window(Base):
    def closeEvent(self, ev):
        QShortcut('Ctrl+Alt+K', self)
        try:
            Image.open('x')
        except Exception:
            pass
        try:
            os.remove('y')
        except OSError:
            pass  # soubor už tu být nemusí
        print('ladění')


def load():
    global _state
    _state = json.load(open('settings.json'))
    util.neni_tu()
    return eval('1')


def nikdo():
    # a = load()
    # if a:
    #     b = a[0]
    #     print(b)
    #     return b
    # c = load(a)
    # c.close()
    return 1
"""


def git_repo(root):
    subprocess.run(['git', 'init', '-q'], cwd=root)


def python_desktop():
    with tempfile.TemporaryDirectory() as root:
        write(root, 'src/app.py', APP)
        write(root, 'src/util.py', '"""Pomocné funkce."""\ntry:\n    import volitelna_knihovna\nexcept ImportError:\n    volitelna_knihovna = None\n\n\n'
              'def dlouha(x):\n' + ''.join(f'    if x == {i}:\n        x += {i}\n' for i in range(45)) + '    return x\n\n\nprint(dlouha(1), volitelna_knihovna)\n')
        write(root, 'tests/test_ulozeni.py', 'def test_vicestranovy_tiff():\n    assert True\n')
        write(root, 'requirements.txt', 'pillow==12.0.0\nPySide6==6.9.0\n')
        write(root, 'project.json', {'id': 'okno', 'budgets': {'start_ms': 1000}, 'std': {'stage': 'S2', 'type': 'desktop', 'data_safety': {
            'vicestrankovy': 'tests/test_ulozeni.py::test_vicestranovy_tiff', 'stejny_soubor': 'netýká se: program soubory nepřesouvá',
            'pad_programu': 'tests/test_ulozeni.py::test_neni', 'existujici_cil': 'tests/neni.py::test_x'}}})
        git_repo(root)
        a = Audit(root)
        expect('K1 Python: nedeklarovaná knihovna ano, volitelný import a vlastní modul ne', a.val('K1', 'unresolved_imports') == 1, a.det('K1'))
        expect('K1 Python: jméno, které modul nemá', a.val('K1', 'unknown_api') == 1 and 'neni_tu' in a.det('K1'), a.det('K1'))
        expect('K3 Python: except: pass bez důvodu ano, s důvodem ne', a.val('K3', 'swallowed_per_kloc') > 0 and 'celkem 1' in a.det('K3'), a.det('K3'))
        expect('K7: abstraktní NotImplementedError není nedodělek', a.val('K7', 'placeholders') == 0, a.det('K7'))
        expect('B2 Python: funkce o 92 řádcích a složitost 46', a.val('B2', 'max_fn_lines') == 92 and a.val('B2', 'complex_per_kloc') > 0, a.det('B2'))
        expect('B5 Python: zakomentovaný kód a nevolaná funkce', a.val('B5', 'commented_blocks') == 1 and 'nikdo' in a.det('B5'), a.det('B5'))
        expect('C4 Python: global', a.val('C4', 'globals') == 1, a.det('C4'))
        expect('G5 a I4 Python: print a eval', a.val('G5', 'console_calls') >= 1 and a.val('I4', 'unsafe_score') >= 1, (a.det('G5'), a.det('I4')))
        expect('desktop C3: json.load mimo try', a.val('C3', 'unguarded_storage') == 1, a.det('C3'))
        expect('desktop D3, E2: zavření okna, zkratka mimo registr a Ctrl+Alt (AltGr)',
               a.f('D3') == 1 and a.val('E2', 'key_scatter_files') == 1 and a.val('E2', 'reserved_keys') == 1, a.det('E2'))
        expect('D6: 2 z 8 scénářů; chybějící soubor ani jméno zkoušky neprojde', a.val('D6', 'data_safety_pct') == 25, a.det('D6'))
        expect('F6: rozpočet bez měření nejvýš 0,5', a.f('F6') == 0.5, a.det('F6'))
        run('attest', 'F6', '440', '--key', 'start_ms', '--note', 'CI Windows', '--repo', root)
        expect('F6 z měření', Audit(root).f('F6') == 1)
        run('map', root)
        with open(os.path.join(root, 'docs', 'MAP.md'), encoding='utf-8') as h:
            expect('std map: účel z dokumentačního řetězce', 'Pomocné funkce.' in h.read())


CS = """using System;
namespace A {
  public class Okno {
    static string Text(double x, bool tucne = false, string z = "}") { return $"{x:0.0} {{ {(tucne ? "a" : "b")} }}" + z; }
    void Nevolana() { }
    public void Uloz() {
      try { Console.WriteLine(Text(1.5)); } catch { }
      try { Text(2); } catch (Exception) { /* náhled není nutný */ }
%s    }
  }
}
"""


def csharp():
    with tempfile.TemporaryDirectory() as root:
        write(root, 'src/Okno.cs', CS % ''.join(f'      Text({i});\n' for i in range(90)))
        write(root, 'project.json', {'id': 'cs', 'std': {'stage': 'S2', 'type': 'desktop'}})
        git_repo(root)
        a = Audit(root)
        expect('B2 C#: metoda o 94 řádcích; výchozí parametr a $"…" lexer nerozhodí', a.val('B2', 'max_fn_lines') == 94, a.det('B2'))
        expect('B5 C#: soukromá metoda, kterou nikdo nevolá', 'metoda Nevolana' in a.det('B5') and 'Text' not in a.det('B5'), a.det('B5'))
        expect('K3 C#: prázdný catch ano, catch s důvodem ne', 'celkem 1' in a.det('K3'), a.det('K3'))
        expect('K1 C#: jména hlídá překladač', a.by['K1']['status'] == 'na', a.by['K1'])


def javascript():
    blok = ''.join(f'  const polozka{i} = vstup.radek{i} * koeficient + posun.hodnota{i};\n' for i in range(8))
    with tempfile.TemporaryDirectory() as root:
        write(root, 'src/a.js', "import { B, nic } from './b.js';\nimport { x } from './neni.js';\nimport * as T from 'balik-xyz';\n"
              "export function f(vstup, koeficient, posun) {\n" + blok + "  try { B(); } catch (e) {}\n  try { x(); } catch (e) { /* starý prohlížeč */ }\n  return [T, nic];\n}\n")
        write(root, 'src/b.js', "export const A = 1, B = () => 2;\nexport function g(vstup, koeficient, posun) {\n" + blok + "  return A;\n}\n")
        write(root, 'src/tabulka.js', ''.join(f'export const klic{i} = {i} * 3;\n' for i in range(250)))
        write(root, 'test/t1.mjs', "await page.evaluate(async () => { const m = await import('./jen-na-strance.js'); return m; });\n")
        write(root, 'test/t7_hlidac.cjs', "// ubírá rozlišení podle času snímku: govern\n")
        write(root, 'package.json', {'name': 'js', 'version': '1.0.0', 'license': 'MIT'})
        write(root, 'project.json', {'id': 'js', 'std': {'stage': 'S3', 'proof': {'F5': 'test/t7_hlidac.cjs::govern', 'E4': 'test/neni.cjs'}}})
        git_repo(root)
        a = Audit(root)
        expect('K1 JS: chybějící soubor, balíček a nevyvezené jméno ano, import uvnitř page.evaluate ne',
               a.val('K1', 'unresolved_imports') == 3 and 'nevyváží nic' in a.det('K1'), a.det('K1'))
        expect('K1 JS: druhá konstanta v jednom exportu je vyvezená', 'nevyváží B' not in a.det('K1'), a.det('K1'))
        expect('K2: stejný blok ve dvou souborech', a.val('K2', 'dup_blocks_per_kloc') > 0, a.det('K2'))
        expect('K3 JS: prázdný catch ano, s důvodem ne', 'celkem 1' in a.det('K3'), a.det('K3'))
        expect('std.proof: doloženo zkouškou, neexistující zkouška nestačí', a.f('F5') == 1 and a.by['E4']['status'] == 'unknown',
               (a.det('F5'), a.det('E4')))
        write(root, 'src/jadro.rs', 'fn main() {}\n' * 2000)
        expect('většina kódu v jazyce, který kontrola nečte = neověřeno', Audit(root).by['B1']['status'] == 'unknown')


def racna():
    with tempfile.TemporaryDirectory() as root:
        write(root, 'src/a.js', 'export const a = 1;\n')
        write(root, 'project.json', {'id': 'r', 'std': {'stage': 'S2'}})
        git_repo(root)
        run('accept', root)
        write(root, 'src/a.js', 'window.a=1;window.b=1;window.c=1;window.d=1;\n' + 'const x = 1;\n' * 1700)
        write(root, 'src/old/a_old.js', 'export const a = 1;\n')
        a = Audit(root, '--ratchet')
        expect('ráčna: zhoršení vrací 1', a.code == 1 and any(x.startswith('B1') for x in a.rep['regressions']), a.rep['regressions'])
        for sid in {x.split()[0] for x in a.rep['regressions']} - {'B1', 'C4'}:
            run('waive', sid, '--reason', 'záměr', '--until', '2099-01-01', '--repo', root)
        base = os.path.join(root, '.std', 'baseline.json')
        with open(base, encoding='utf-8') as h:
            b = json.load(h)
        b['std_version'] = '1.3.0'
        write(root, '.std/baseline.json', b)
        a = Audit(root, '--ratchet')
        expect('ráčna: jinak měřený standard se starší základnou nesrovnává, výjimku hlásí zvlášť',
               a.code == 0 and a.rep['trend'].get('B1') == '≠' and any(x.startswith('A2') for x in a.rep['waived_regressions']),
               (a.rep['regressions'], a.rep['waived_regressions'], a.rep['trend']))


def denik():
    with tempfile.TemporaryDirectory() as root:
        git_repo(root)
        subprocess.run(['git', 'config', 'user.name', 'Claude'], cwd=root)
        run('init', root, '--stage', 'S1', '--docs', '--type', 'desktop')
        with open(os.path.join(root, 'project.json'), encoding='utf-8') as h:
            expect('init: AI není autor', json.load(h)['author'] == '')
        expect('I2: ukázka ze šablony credits.json není dílo projektu', 'CC BY' not in Audit(root).det('I2'), Audit(root).det('I2'))
        write(root, '.std/lessons.md', '- Ukládání souboru vždy přes dočasný soubor.\n- Klávesnice česká.\n')
        s = run('session', 'start', 'ukládat soubory bezpečně', '--repo', root)
        expect('session start: lekce k tématu', 'dočasný' in s.stdout and 'Klávesnice' not in s.stdout, s.stdout)
        bad = run('log', 'exp', 'x', '--res', 'nesmysl', '--repo', root)
        expect('log: neznámý výsledek odmítne bez výpisu zásobníku', bad.returncode == 2 and 'Traceback' not in bad.stderr, bad.stderr[-200:])
        bug = run('log', 'bug', 'přepsaný soubor ' + 'a' * 200, '--at', '2026-12-24T10:00', '--repo', root)
        expect('log: připomene zkoušku a zkrácení', '--test' in bug.stdout and 'zkrácen' in bug.stdout, bug.stdout + bug.stderr)
        with open(os.path.join(root, '.std', 'journal.jsonl'), encoding='utf-8') as h:
            e = json.loads(h.read().strip().split('\n')[-1])
        expect('log --at: skutečný čas a štítek zpetne', e['t'] == '2026-12-24T10:00:00' and e['tags'] == ['zpetne'], e)
        end = run('session', 'end', 'hotovo', '--repo', root)
        expect('session end: řekne, co chybí', 'není jediný záznam' in end.stdout and 'základna' in end.stdout, end.stdout[-400:] + end.stderr[-300:])
        den = os.path.join(root, 'spolecny')
        write(den, 'journal/jiny.jsonl', json.dumps({'t': dt.datetime.now().isoformat(), 'k': 'note', 'x': 'cizí'}) + '\n')
        run('share', root, '--to', den)
        again = run('share', root, '--to', den)
        expect('share: spojí deník jednou a cizí nechá', '3 → 3' in again.stdout and os.path.exists(os.path.join(den, 'global.md')), again.stdout + again.stderr[-300:])


def main():
    for case in (python_desktop, csharp, javascript, racna, denik):
        case()
