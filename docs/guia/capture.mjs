// Captures the dashboard screens shown by docs/guia/index.html.
//
//   PLAYWRIGHT=<dir with node_modules/playwright> \
//   FULL=<login URL of a finished workspace> INI=<one with a run just created> \
//   EMPTY=<one fresh from `morfeo init`> HIDE='<surname>|<surname>' \
//   THESIS=<a thesis proposal> THESIS_NEW=<one fresh from `morfeo init --flujo tesis`> \
//   THESIS_LINKED=<the thesis in `final` mode, its papers linked> \
//   THESIS_FINAL=<the same, its papers imported> SITE=<the public page of the thesis> \
//   [GUIDE_LANG=es] node docs/guia/capture.mjs [shot-id ...]
//
// The guide shows the dashboard in the language of its text. English, the
// default, is saved in shots/en/ and SHOTS_EN; Spanish in shots/ and SHOTS.
// shots.spec.json names what each shot looks for with the Spanish labels, and
// shots.en.json holds the English counterpart of each one.
//
// Serve COPIES of the workspaces: the dashboard writes derived files when it
// starts. Each shot is saved as shots/<id>.webp, and shots.js records the box
// of every marked element, so the page can point at it. Home paths, workspace
// paths, amounts of money and e-mail addresses are rewritten in the page before
// the capture; the lines of the PDF that match HIDE (people's names) or the
// shot's own `blur` pattern are blurred.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readBoxes, writeBoxes } from './boxes.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(join(process.env.PLAYWRIGHT, 'x.js'))('playwright');
const LANG = process.env.GUIDE_LANG === 'es' ? 'es' : 'en';
const OUT = LANG === 'es' ? join(HERE, 'shots') : join(HERE, 'shots', 'en');
const W = 1200, H = 720, SCALE = 1.6, LANES = 5;

// ws: a key of URLS, or github for a screen of github-screens.mjs; tab: dashboard tab; run: script that reaches the
// screen; at: element scrolled under the top bar;
// open: a page of its own instead of the board; clip: also record a WebM;
// status: keep the board's status strip and the
// CLI button; page, down: page of the PDF and pixels scrolled below its top; judge,
// translation: open that fold; shared: its text is the project's own, so both
// languages show the Spanish capture; then: script that runs once the page is there; marks: name -> selector, or
// [selector, enclosing selector].
const labels = LANG === 'es' ? [] : Object.entries(JSON.parse(readFileSync(join(HERE, 'shots.en.json'), 'utf8'))).sort(([a], [b]) => b.length - a.length);
const SHOTS = JSON.parse(labels.reduce((text, [es, en]) => text.replaceAll(es, en), readFileSync(join(HERE, 'shots.spec.json'), 'utf8')));
const wanted = process.argv.slice(2);
// The GitHub screens and their boxes belong to github-screens.mjs.
const todo = SHOTS.filter((s) => s.ws !== 'github' && !(LANG === 'en' && s.shared) && (!wanted.length || wanted.includes(s.id)));
const boxesFile = join(HERE, 'shots.js');
const all = readBoxes(boxesFile), boxes = LANG === 'es' ? all.SHOTS : all.SHOTS_EN;
mkdirSync(OUT, { recursive: true });
const URLS = {
  full: process.env.FULL, ini: process.env.INI, empty: process.env.EMPTY,
  thesis: process.env.THESIS, thesisNew: process.env.THESIS_NEW, thesisLinked: process.env.THESIS_LINKED, thesisFinal: process.env.THESIS_FINAL, site: process.env.SITE,
};

const browser = await chromium.launch({ channel: 'chrome', args: ['--use-gl=angle', '--use-angle=gl-egl', '--ignore-gpu-blocklist', '--enable-gpu'] });
const encoder = await (await browser.newContext()).newPage();

// Rewrites private text in the page and returns the boxes to blur in the PDF.
function scrub([user, hide, extra, lang]) {
  const names = hide ? new RegExp(hide, 'g') : null, own = extra ? new RegExp(extra) : null, blur = [];
  const rules = [[new RegExp(`\\b${user}\\b`, 'g'), lang === 'es' ? 'usuario' : 'user'], [/\/(?:tmp|home|Users)\/[^\s"'<>)]*?\/(?=ecosistema-agentes|unemployment-thesis|labor-evidence-platform)/g, '~/Documents/'],
    [/\/(?:home|Users)\/[^/\s"'<>)]+/g, '~'], [/[\w.+-]+@[\w-]+(?:\.[\w-]+)+/g, lang === 'es' ? 'autor@universidad.edu' : 'author@university.edu'], [/\$\s?\d[\d.]*\d/g, '$ ···']];
  if (lang === 'en') rules.push([/ecosistema-agentes/g, 'agent-ecosystem'], [/Ecosistema agentes/g, 'Agent ecosystem']);
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const layer = n.parentElement?.closest('.textLayer'), t = n.nodeValue;
    if (layer) {
      if ((names && t.search(names) >= 0) || own?.test(t)) { const r = n.parentElement.getBoundingClientRect(); blur.push([r.x - 3, r.y - 2, r.width + 6, r.height + 4]); }
      continue;
    }
    let v = rules.reduce((x, [a, b]) => x.replace(a, b), t);
    if (names) v = v.replace(names, '···');
    if (v !== t) n.nodeValue = v;
  }
  return blur;
}

async function webp(png, blur, scale) {
  const data = await encoder.evaluate(async ([data, blur, k]) => {
    const img = new Image(); img.src = `data:image/png;base64,${data}`; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    for (const box of blur) {
      const [x, y, w, h] = box.map((v) => v * k);
      g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.filter = `blur(${8 * k}px)`; g.drawImage(img, 0, 0); g.restore();
    }
    return c.toDataURL('image/webp', 0.82).split(',')[1];
  }, [png.toString('base64'), blur, scale]);
  return Buffer.from(data, 'base64');
}

// A graph or a deck in a page of its own. With `clip`, a short WebM is recorded
// beside the still that serves as its poster. Cut the loading part and loop it with
//   ffmpeg -ss <seconds> -i <id>.webm -filter_complex \
//     "[0:v]setpts=PTS/2,fps=25,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1" \
//     -an -c:v libvpx-vp9 -crf 36 -b:v 0 out.webm
async function own(s) {
  const size = { width: W, height: H };
  const ctx = await browser.newContext({ viewport: size, deviceScaleFactor: s.clip ? 1 : SCALE, ...(s.clip ? { recordVideo: { dir: OUT, size } } : {}) });
  const page = await ctx.newPage();
  const url = new URL(s.open, URLS[s.ws]);
  if (LANG === 'en') url.searchParams.set('lang', 'en');
  await page.goto(url.href);
  await page.waitForTimeout(s.wait ?? 6000);
  for (const key of s.keys ?? []) { await page.keyboard.press(key); await page.waitForTimeout(250); }
  if (s.run) { await page.evaluate(s.run); await page.waitForTimeout(1500); }
  if (s.keys) await page.waitForTimeout(900);
  const blur = await page.evaluate(scrub, [process.env.USER || 'user', process.env.HIDE, s.blur, LANG]);
  writeFileSync(join(OUT, `${s.id}.webp`), await webp(await page.screenshot(), blur, s.clip ? 1 : SCALE));
  boxes[s.id] = {};
  if (s.clip) {
    await page.waitForTimeout(5000);
    await page.close();
    await page.video().saveAs(join(OUT, `${s.id}.webm`));
    await page.video().delete();
  }
  await ctx.close();
}

// A page of the PDF counts as ready when its text layer exists: names are found,
// and blurred, through that layer. Without it the shot is not taken.
async function pdfPage(page, s) {
  await page.evaluate((n) => goToPdfPage(n), s.page);
  await page.waitForFunction((n) => document.querySelectorAll(`#pdfTextLayer-${n} span`).length > 5, s.page, { timeout: 15000 });
  await page.waitForTimeout(1500);
  await page.evaluate((dy) => { document.getElementById('pdfPagesStrip').scrollBy({ top: dy, behavior: 'instant' }); }, s.down ?? 0);
  await page.waitForTimeout(900);
}

async function lane(items) {
  const pages = {};
  for (const s of items) {
    if (s.open) { await own(s); continue; }
    let page = pages[s.ws];
    if (!page) {
      const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE });
      await ctx.addInitScript((lang) => { try { localStorage.setItem('morfeo.lang', lang); } catch { /* sandboxed frame */ } }, LANG);
      page = pages[s.ws] = await ctx.newPage();
      await page.goto(URLS[s.ws]);
      await page.waitForTimeout(3000);
    }
    await page.evaluate(() => { for (const f of ['closeDrawer', 'closePhaseExecModal', 'closeSectionStructureModal', 'closeStyleDrawer']) try { window[f]?.(); } catch { /* it was closed */ } window.scrollTo(0, 0); });
    await page.evaluate((t) => navigateTab(t), s.tab);
    await page.waitForTimeout(s.tab === 'preview' ? 2500 : 900);
    if (s.run) { await page.evaluate(s.run); await page.waitForTimeout(s.wait ?? 1200); }
    // The folds of the PDF tab open by themselves once their data arrives.
    if (s.tab === 'preview') await page.evaluate(([j, tr]) => { document.getElementById('previewJudgeFold').open = !!j; document.getElementById('previewTranslationFold').open = !!tr; }, [s.judge, s.translation]);
    if (s.page) await pdfPage(page, s);
    if (s.then) { await page.evaluate(s.then); await page.waitForTimeout(900); }
    for (const [sel, text] of Object.entries(s.fill ?? {})) await page.locator(sel).first().fill(text, { timeout: 2500 }).catch(() => console.log(`MISSING ${s.id} fill`));
    await page.evaluate((keep) => { document.getElementById('boardStatus').style.display = keep ? '' : 'none'; document.getElementById('morfeoAssistantFab').style.display = keep ? '' : 'none'; }, !!s.status);
    if (s.at) {
      // Twice: a fold that fills late moves what is below it.
      for (let i = 0; i < 2; i += 1) {
        await page.locator(s.at).first().evaluate((el) => {
          const bar = document.querySelector('.topbar').getBoundingClientRect().height;
          window.scrollBy({ top: el.getBoundingClientRect().top - bar - 14, behavior: 'instant' });
        }, null, { timeout: 2500 }).catch(() => console.log(`MISSING ${s.id} at`));
        await page.waitForTimeout(500);
      }
    }
    const blur = await page.evaluate(scrub, [process.env.USER || 'user', process.env.HIDE, s.blur, LANG]);
    writeFileSync(join(OUT, `${s.id}.webp`), await webp(await page.screenshot(), blur, SCALE));
    const found = {};
    for (const [name, sel] of Object.entries(s.marks ?? {})) {
      const [css, outer] = [sel].flat();
      const b = await page.locator(css).first().evaluate((el, o) => {
        const r = (o ? el.closest(o) : el).getBoundingClientRect();
        return [r.left, r.top, r.right, r.bottom];
      }, outer, { timeout: 1500 }).catch(() => null);
      const box = b && [Math.max(0, b[0]), Math.max(0, b[1]), Math.min(W, b[2]), Math.min(H, b[3])].map(Math.round);
      if (!box || box[2] <= box[0] || box[3] <= box[1]) console.log(`MISSING ${s.id}.${name}`);
      else found[name] = [box[0], box[1], box[2] - box[0], box[3] - box[1]];
    }
    boxes[s.id] = found;
  }
}

await Promise.all(Array.from({ length: LANES }, (_, k) => lane(todo.filter((_, i) => i % LANES === k))));
await browser.close();
writeBoxes(boxesFile, all);
console.log(`${todo.length} shots (${LANG})`);
