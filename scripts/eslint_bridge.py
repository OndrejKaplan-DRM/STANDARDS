"""Volitelné napojení na ESLint (std check --eslint): přesná čísla ze syntaktického stromu místo odhadu z textu.

Bere jen vestavěná pravidla ESLintu (žádné pluginy), konfiguraci si std vyrobí sám v dočasné složce a do repa
nic nezapisuje. ESLint hledá v node_modules projektu, pak v PATH, nakonec `npx --yes eslint@9` (potřebuje síť).
Když ESLint není, kontroly běží dál na heuristikách a report to uvede.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile

RULES = {
    'max-lines-per-function': ['warn', {'max': 80, 'skipBlankLines': True, 'skipComments': True, 'IIFEs': True}],
    'complexity': ['warn', 20],   # výchozí mez ESLintu; kalibrace 2026-12-05: FireLab 2,1, xEngine 1,7 funkcí na 1 000 ř.
    'max-depth': ['warn', 5],
    'no-unused-vars': ['warn', {'args': 'none', 'caughtErrors': 'none', 'ignoreRestSiblings': True}],
    'no-eval': 'warn', 'no-implied-eval': 'warn', 'no-new-func': 'warn',
    'no-empty': ['warn', {'allowEmptyCatch': False}],
    'no-console': ['warn', {'allow': ['warn', 'error', 'info', 'table', 'group', 'groupEnd', 'time', 'timeEnd']}],
}
# no-implied-eval pozná setTimeout('kód') jen u známých globálů, proto je vyjmenovat
GLOBALS = {k: 'readonly' for k in ('window', 'self', 'globalThis', 'document', 'setTimeout', 'setInterval', 'execScript')}
CONFIG = """export default [
  {{ files: ['**/*.js', '**/*.mjs'], languageOptions: {{ ecmaVersion: 'latest', sourceType: 'module', globals: {g} }}, rules: {rules} }},
  {{ files: ['**/*.cjs'], languageOptions: {{ ecmaVersion: 'latest', sourceType: 'commonjs', globals: {g} }}, rules: {rules} }},
];
"""


def _find(root):
    local = os.path.join(root, 'node_modules', '.bin', 'eslint')
    if os.path.exists(local):
        return [local]
    if shutil.which('eslint'):
        return ['eslint']
    if shutil.which('npx'):
        return ['npx', '--yes', 'eslint@9']
    return None


def run(repo, files, timeout=300):
    """Vrátí {'ok': bool, 'why': str, 'files': {soubor: [zprávy]}, 'fatal': [soubory, které nejde přečíst]}."""
    js = [f for f in files if repo.ext(f) in ('.js', '.mjs', '.cjs')]
    if not js:
        return {'ok': False, 'why': 'žádné soubory JS', 'files': {}, 'fatal': []}
    cmd = _find(repo.root)
    if not cmd:
        return {'ok': False, 'why': 'ESLint ani npx nenalezen', 'files': {}, 'fatal': []}
    with tempfile.TemporaryDirectory() as tmp:
        cfg = os.path.join(tmp, 'eslint.config.mjs')
        with open(cfg, 'w', encoding='utf-8') as h:
            h.write(CONFIG.format(rules=json.dumps(RULES), g=json.dumps(GLOBALS)))
        args = cmd + ['--config', cfg, '--format', 'json', '--no-warn-ignored'] + js
        try:
            p = subprocess.run(args, cwd=repo.root, capture_output=True, text=True, timeout=timeout)
        except (subprocess.TimeoutExpired, OSError) as ex:
            return {'ok': False, 'why': f'ESLint selhal: {ex}', 'files': {}, 'fatal': []}
    try:
        data = json.loads(p.stdout or '[]')
    except ValueError:
        return {'ok': False, 'why': 'ESLint nevrátil JSON: ' + (p.stderr or '')[:200], 'files': {}, 'fatal': []}
    out, fatal = {}, []
    for r in data:
        rel = os.path.relpath(r['filePath'], repo.root).replace(os.sep, '/')
        msgs = r.get('messages', [])
        if any(m.get('fatal') for m in msgs):
            fatal.append(rel)
            continue
        out[rel] = msgs
    return {'ok': True, 'why': f'ESLint {len(out)} souborů' + (f', nečitelných {len(fatal)}' if fatal else ''),
            'files': out, 'fatal': fatal}


def summary(es, only=None):
    """Souhrn pro kontroly: délky funkcí, složitost, nepoužité symboly, eval, prázdné bloky, console. only = množina souborů."""
    fn_len, complex_fns, unused, evals, empty, console = [], [], 0, 0, 0, 0
    for f, msgs in es['files'].items():
        if only is not None and f not in only:
            continue
        for m in msgs:
            rid = m.get('ruleId')
            if rid == 'max-lines-per-function':
                n = re.search(r'\((\d+)\)', m.get('message', ''))
                fn_len.append((int(n.group(1)) if n else 81, f'{f}:{m.get("line")}'))
            elif rid == 'complexity':
                n = re.search(r'complexity of (\d+)', m.get('message', ''))
                complex_fns.append((int(n.group(1)) if n else 21, f'{f}:{m.get("line")}'))
            elif rid == 'no-unused-vars':
                unused += 1
            elif rid in ('no-eval', 'no-implied-eval', 'no-new-func'):
                evals += 1
            elif rid == 'no-empty':
                empty += 1
            elif rid == 'no-console':
                console += 1
    fn_len.sort(reverse=True)
    complex_fns.sort(reverse=True)
    return {'fn_len': fn_len, 'complex': complex_fns, 'unused': unused, 'evals': evals, 'empty': empty, 'console': console}
