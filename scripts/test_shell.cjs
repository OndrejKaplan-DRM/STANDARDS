// Test šablon std-core.js + std-shell.js v headless Chromiu (Playwright). Spuštění:
//   node scripts/test_shell.cjs            (Playwright z globálních npm modulů nebo NODE_PATH)
// Soubory servíruje přes page.route, takže nepotřebuje server ani síť.
const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  const tries = ['playwright', '/opt/npm-tools/node_modules/playwright'];
  try { tries.push(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'playwright')); } catch { /* */ }
  for (const t of tries) { try { return require(t); } catch { /* další */ } }
  throw new Error('Playwright nenalezen (npm i -g playwright)');
}

const TPL = path.join(__dirname, '..', 'templates');
const BASE = 'http://std.test/';
const results = [];
const ok = (name, cond, info = '') => { results.push({ name, ok: !!cond, info }); console.log(`${cond ? 'PASS' : 'FAIL'} ${name}${info ? ' — ' + info : ''}`); };

(async () => {
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 720 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.route(`${BASE}**`, (route) => {
    const f = path.join(TPL, new URL(route.request().url()).pathname.replace(/^\//, ''));
    if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: 'nenalezeno' });
    const type = f.endsWith('.js') ? 'text/javascript' : 'text/html';
    return route.fulfill({ body: fs.readFileSync(f), contentType: `${type}; charset=utf-8` });
  });

  await page.goto(`${BASE}demo.html`);
  await page.waitForFunction(() => globalThis.__app && __app.frames > 5);
  ok('start bez chyb v konzoli', errors.length === 0, errors.join(' | '));
  ok('ozubené kolo je v DOM', await page.locator('.std-gear').count() === 1);

  await page.keyboard.press('F10');
  const tabs = await page.locator('.std-tab').allTextContents();
  ok('F10 otevře panel se záložkami', ['Nastavení', 'Zvuk', 'Ovládání', 'O aplikaci'].every((t) => tabs.includes(t)), tabs.join(', '));
  const f0 = await page.evaluate(() => __app.frames);
  await page.waitForTimeout(250);
  ok('otevřený panel pozastaví smyčku', (await page.evaluate(() => __app.frames)) === f0);
  await page.screenshot({ path: path.join(__dirname, '..', '..', 'shell_panel.png') });

  await page.locator('#std-speed').fill('2.5');
  await page.locator('#std-speed').dispatchEvent('input');
  ok('posuvník zapíše nastavení', (await page.evaluate(() => __app.settings.get('speed'))) === 2.5);
  await page.keyboard.press('Escape');
  ok('Esc zavře panel', (await page.locator('.std-panel').count()) === 0);

  await page.reload();
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  ok('nastavení přežije reload', (await page.evaluate(() => __app.settings.get('speed'))) === 2.5);

  await page.evaluate(() => localStorage.setItem('demo.settings', '{rozbité json'));
  errors.length = 0;
  await page.reload();
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  ok('poškozené úložiště → výchozí hodnoty bez chyby', errors.length === 0 && (await page.evaluate(() => __app.settings.get('speed'))) === 1);

  await page.evaluate(() => localStorage.setItem('demo.settings', JSON.stringify({ v: 2, d: { speed: 'NaN', count: 99999 } })));
  await page.reload();
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  const sv = await page.evaluate(() => [__app.settings.get('speed'), __app.settings.get('count')]);
  ok('neplatné hodnoty se ořežou na rozsah', sv[0] === 1 && sv[1] === 2000, JSON.stringify(sv));

  await page.evaluate(() => localStorage.setItem('demo.settings', JSON.stringify({ v: 1, d: { particles: 300 } })));
  await page.reload();
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  ok('migrace verze 1 → 2', (await page.evaluate(() => __app.settings.get('count'))) === 300);

  const km = await page.evaluate(async () => {
    const { createKeymap } = await import('./std-core.js');
    const k = createKeymap({ a: { keys: ['KeyW'], context: 'hra' }, b: { keys: ['KeyW'], context: 'hra' },
      c: { keys: ['KeyW'], context: 'menu' }, d: { keys: ['Ctrl+KeyW', 'F11'] } });
    return { conflicts: k.conflicts().length, reserved: k.reserved().length };
  });
  ok('registr kláves najde kolizi v kontextu a rezervované klávesy', km.conflicts === 1 && km.reserved === 2, JSON.stringify(km));

  await page.keyboard.press('KeyP');
  const fp = await page.evaluate(() => __app.frames);
  await page.waitForTimeout(250);
  ok('klávesa z registru (P = pauza) funguje', (await page.evaluate(() => __app.frames)) === fp);
  await page.keyboard.press('KeyP');

  await page.goto(`${BASE}demo.html?dev=1`);
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  await page.keyboard.press('F10');
  ok('dev režim přidá záložku Vývojář', (await page.locator('.std-tab').allTextContents()).includes('Vývojář'));
  await page.goto(`${BASE}demo.html#dev`);
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  ok('dev režim i přes #dev (artefakt pouští jen hash)', await page.evaluate(() => __std.devMode === true));
  await page.goto(`${BASE}demo.html?dev=1`);
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  const cyc = await page.evaluate(() => __std.cycleTest(5));
  ok('test cyklu bez úniku: nárůst 0 %', cyc && cyc.growthPct === 0, JSON.stringify(cyc?.growth));
  await page.goto(`${BASE}demo.html?dev=1&leak=1`);
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  const leak = await page.evaluate(() => __std.cycleTest(5));
  ok('test cyklu odhalí záměrný únik', leak && leak.growthPct > 0, `nárůst ${leak?.growthPct} %`);

  await page.goto(`${BASE}demo.html`);
  await page.waitForFunction(() => globalThis.__app && __app.frames > 2);
  const freed = await page.evaluate(() => __std.quit());
  const fq = await page.evaluate(() => __app.frames);
  await page.waitForTimeout(300);
  const after = await page.evaluate(() => ({ frames: __app.frames, owned: __app.app.d.count(), live: __app.live.objects }));
  ok('Konec uvolní prostředky a zastaví smyčku', freed > 0 && after.frames === fq && after.owned === 0 && after.live === 0, `uvolněno ${freed}, ${JSON.stringify(after)}`);
  ok('obrazovka konce je vidět', (await page.locator('.std-end').count()) === 1);
  await page.locator('.std-end button').click();
  await page.waitForFunction(() => __app.frames > 3);
  ok('Spustit znovu rozběhne aplikaci', (await page.evaluate(() => __app.live.objects)) === 1);

  await browser.close();
  const failed = results.filter((r) => !r.ok).length;
  console.log(`\n${results.length - failed}/${results.length} prošlo`);
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
