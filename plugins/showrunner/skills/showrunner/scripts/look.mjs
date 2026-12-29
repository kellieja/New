#!/usr/bin/env node
// Open the kit's page as a visitor would and record what happens.
// Usage: node look.mjs <kit-folder>
// Needs Playwright. Writes screenshots to <kit>/looks/. Exit code 1 if anything FAILs, 3 if it couldn't run.
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';

const kit = process.argv[2] && path.resolve(process.argv[2]);
if (!kit || !existsSync(path.join(kit, 'site/index.html'))) {
  console.log('Usage: node look.mjs <kit-folder>   (needs site/index.html inside)');
  process.exit(2);
}

function findPlaywright() {
  const bases = [path.join(process.cwd(), 'x.js'), path.join(kit, 'x.js'), import.meta.url];
  try { bases.push(path.join(execSync('npm root -g', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(), 'x.js')); } catch { /* no npm */ }
  for (const base of bases) {
    for (const name of ['playwright', 'playwright-core', '@playwright/test']) {
      try { return createRequire(base)(name); } catch { /* try the next one */ }
    }
  }
  return null;
}
const pw = findPlaywright();
if (!pw) {
  console.log('SKIPPED: Playwright is not installed. Check the page in a browser by hand and say so in LAUNCH.md.');
  process.exit(3);
}

const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.mp4': 'video/mp4', '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary' };
const root = path.join(kit, 'site');
const server = createServer(async (req, res) => {
  try {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p.endsWith('/')) p += 'index.html';
    const file = path.join(root, p);
    if (!file.startsWith(root + path.sep)) throw new Error('outside site');
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream' });
    res.end(body);
  } catch { res.writeHead(404); res.end(); }
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/`;
const looks = path.join(kit, 'looks');
await mkdir(looks, { recursive: true });

const rows = [];
const add = (level, where, message) => { if (!rows.some((r) => r.where === where && r.message === message)) rows.push({ level, where, message }); };

// Runs in the page. Text that is laid out but can't be seen.
const hiddenText = () => {
  const out = [];
  let all = 0, gone = 0;
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const t = walk.currentNode.textContent.trim();
    const el = walk.currentNode.parentElement;
    if (t.length < 3 || !el || el.closest('script,style,noscript,template,[hidden],[aria-hidden="true"],dialog:not([open]),details:not([open]),[role="img"],[role="alert"],[role="status"],[aria-live]')) continue;
    let seen = 1;
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.display === 'none') { seen = -1; break; }
      if (s.visibility === 'hidden') seen = 0;
      seen *= parseFloat(s.opacity);
    }
    if (seen < 0) continue;
    all += t.length;
    if (seen < 0.1) { gone += t.length; if (out.length < 3) out.push(t.slice(0, 50)); }
  }
  return { share: all ? gone / all : 0, all, out };
};

const VIEWS = [
  { name: 'phone', width: 390, height: 844, isMobile: true, hasTouch: true },
  { name: 'small-phone', width: 320, height: 640, isMobile: true, hasTouch: true, brief: true },
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'still', width: 390, height: 844, reducedMotion: 'reduce', brief: true },
  { name: 'no-script', width: 390, height: 844, javaScriptEnabled: false, brief: true },
];

let browser;
try {
  browser = await pw.chromium.launch();
} catch (e) {
  console.log(`SKIPPED: the browser would not start (${String(e.message).split('\n')[0]}). Check the page by hand and say so in LAUNCH.md.`);
  server.close();
  process.exit(3);
}

async function visit(v) {
  const ctx = await browser.newContext({
    viewport: { width: v.width, height: v.height }, isMobile: !!v.isMobile, hasTouch: !!v.hasTouch,
    reducedMotion: v.reducedMotion || 'no-preference', javaScriptEnabled: v.javaScriptEnabled !== false,
  });
  const page = await ctx.newPage();
  let bytes = 0;
  page.on('pageerror', (e) => add('FAIL', v.name, `Script error: ${e.message.slice(0, 140)}`));
  page.on('response', async (r) => {
    if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) add(r.url().startsWith(url) ? 'FAIL' : 'WARN', v.name, `Didn't load (${r.status()}): ${r.url().replace(url, '').slice(0, 100)}`);
    try { bytes += (await r.body()).length; } catch { /* streamed or cancelled */ }
  });
  page.on('requestfailed', (r) => { if (!/ERR_ABORTED/.test(r.failure()?.errorText || '')) add('WARN', v.name, `Couldn't be reached from here: ${r.url().slice(0, 100)}`); });
  await page.goto(url, { waitUntil: 'load', timeout: 20000 });
  await page.waitForTimeout(v.javaScriptEnabled === false ? 200 : 2500); // let an opening animation finish

  // Phones widen the page to fit overflow, so measure against the real screen, not innerWidth.
  const first = await page.evaluate((screenW) => {
    const box = (e) => { const r = e.getBoundingClientRect(); return { top: r.top, bottom: r.bottom, h: r.height, w: r.width }; };
    const h1 = document.querySelector('h1');
    const ctas = [...document.querySelectorAll('[data-cta]')].map(box).filter((b) => b.h > 0);
    const de = document.documentElement;
    const wide = [];
    if (de.scrollWidth > screenW + 1) {
      for (const e of document.body.querySelectorAll('*')) {
        const r = e.getBoundingClientRect();
        if (r.right > screenW + 1 && r.width > 0 && wide.length < 3) wide.push(e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : ''));
      }
    }
    return { h1: h1 && box(h1), ctas, over: de.scrollWidth - screenW, wide, tall: de.scrollHeight, vh: innerHeight, body: parseFloat(getComputedStyle(document.body).fontSize) };
  }, v.width);
  await page.screenshot({ path: path.join(looks, `${v.name}-1.png`) });
  if (first.over > 1) add('FAIL', v.name, `Page scrolls sideways by ${Math.round(first.over)}px (${first.wide.join(', ')})`);
  if (v.name === 'phone' || v.name === 'desktop') {
    if (!first.h1 || first.h1.bottom > first.vh || first.h1.h === 0) add('FAIL', v.name, 'The headline isn\'t fully visible on the first screen');
    if (!first.ctas.some((c) => c.top >= 0 && c.bottom <= first.vh)) add('FAIL', v.name, 'No main button is visible on the first screen');
    if (first.ctas.some((c) => c.h < 44)) add('FAIL', v.name, 'A main button is under 44px high');
    if (first.body < 16) add('WARN', v.name, `Body text is ${first.body}px; 16 or more reads better`);
  }

  // Is anything sitting on top of the headline or the first button?
  const covered = await page.evaluate(() => {
    const style = document.createElement('style');
    style.textContent = '*{pointer-events:auto!important}';
    document.head.append(style);
    const out = [];
    for (const [name, el] of [['headline', document.querySelector('h1')], ['main button', [...document.querySelectorAll('main [data-cta], [data-cta]')].find((e) => e.getBoundingClientRect().height > 0)]]) {
      if (!el) continue;
      const r = el.getBoundingClientRect();
      let hits = 0;
      for (const [fx, fy] of [[0.15, 0.2], [0.15, 0.5], [0.15, 0.8], [0.5, 0.5], [0.8, 0.5]]) {
        const top = document.elementFromPoint(r.left + r.width * fx, r.top + r.height * fy);
        // An empty part of a drawing's own box isn't a cover, so ignore the outer svg and canvas.
        if (top && !el.contains(top) && !top.contains(el) && !['svg', 'canvas'].includes(top.tagName.toLowerCase())) hits++;
      }
      if (hits) out.push(name);
    }
    style.remove();
    return out;
  });
  for (const c of covered) add('WARN', v.name, `Something may be sitting on top of the ${c}: check the first screenshot`);

  // Scroll like a person, so anything that waits to appear gets its chance.
  const steps = Math.min(40, Math.ceil(first.tall / (first.vh * 0.7)));
  const shots = v.brief ? [] : [0.2, 0.4, 0.6, 0.8, 1].map((f) => Math.max(1, Math.round(steps * f)));
  for (let i = 1; i <= steps; i++) {
    await page.evaluate((y) => window.scrollTo({ top: y, behavior: 'instant' }), i * first.vh * 0.7);
    await page.waitForTimeout(shots.includes(i) ? 700 : 120);
    if (shots.includes(i)) await page.screenshot({ path: path.join(looks, `${v.name}-${shots.indexOf(i) + 2}.png`) });
  }
  await page.waitForTimeout(400);
  const hid = await page.evaluate(hiddenText);
  if (hid.all < 200) add('FAIL', v.name, `Only ${hid.all} characters of text on the page`);
  if (hid.share > 0.02) add(['still', 'no-script'].includes(v.name) ? 'FAIL' : 'WARN', v.name, `${Math.round(hid.share * 100)}% of the text can't be seen, such as "${hid.out[0]}"`);
  if (!v.brief) {
    await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
    await page.screenshot({ path: path.join(looks, `${v.name}-whole.png`), fullPage: true });
  }
  if (v.name === 'phone') {
    const mb = bytes / 1e6;
    if (mb > 3) add('FAIL', v.name, `Loads ${mb.toFixed(1)} MB in all; too heavy for a phone`);
    else if (mb > 1.5) add('WARN', v.name, `Loads ${mb.toFixed(1)} MB in all; aim for under 1.5`);
  }
  await ctx.close();
}
try {
  await Promise.all(VIEWS.map((v) => visit(v).catch((e) => add('FAIL', v.name, `Couldn't finish: ${String(e.message).split('\n')[0]}`))));
} finally {
  await browser.close();
  server.close();
}

rows.sort((a, b) => a.level.localeCompare(b.level));
for (const r of rows) console.log(`${r.level.padEnd(5)} ${r.where}: ${r.message}`);
const fails = rows.filter((r) => r.level === 'FAIL').length;
console.log(`\n${fails} to fix, ${rows.length - fails} to consider. Screenshots: ${looks}`);
console.log(fails ? 'Not ready.' : 'It works. Now open the screenshots, phone first, and judge it.');
process.exit(fails ? 1 : 0);
