// Builds models.bin: athletes, hair, props. node scripts/models.mjs [names…] rebuilds only those (each model is kept in /tmp/gl-models).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import { sculpt, pack, free } from './sculpt.mjs'; import { body, head, lid, hand, gloveBox } from './people.mjs'; import { HAIR, BEARD, beard, helmetF } from './hair.mjs'; import { headF, bodyF } from './people.mjs'; import { props } from './props.mjs';
const M = {}, def = (k, o, f) => { M[k] = [f, o]; };
// ---------- bodies: sport + sex
const wear = { soccer: { top: 'shirt', bottom: 'shorts', sock: .44, shoe: 'boot' }, nba: { top: 'tank', bottom: 'long', sock: .235, shoe: 'high' }, nfl: { top: 'pads', bottom: 'pants', sock: .46, shoe: 'boot' }, boxing: { top: 'bare', bottom: 'box', sock: .275, shoe: 'boxing' }, tennis: { top: 'shirt', bottom: 'shorts', sock: .165, shoe: 'trainer' } };
for (const [k, o] of Object.entries(wear)) for (const g of ['m', 'f']) { if (g === 'f' && k === 'nfl') continue; const q = { ...o, g }; if (g === 'f' && k === 'boxing') q.top = 'bra'; if (g === 'f' && k === 'tennis') { q.top = 'tank'; q.bottom = 'skirt'; } def(`body_${k}_${g}`, { n: 160, tris: 8800, err: .02, reach: .009 }, () => body(q)); }
// ---------- heads. keep: only what stands out of the collar
for (const g of ['m', 'f']) for (const mood of [0, 1, 2]) def(`head_${g}${mood}`, { n: 150, tris: 6000, ground: false, err: .02, ao: .48, keep: (x, y, z) => y > 1.499 }, () => head(g, mood));
def('lid', { n: 40, tris: 160, ground: false }, lid);
for (const k of ['relax', 'fist', 'open', 'point', 'hold']) def('hand_' + k, { n: 88, tris: 1000, ground: false, err: .006, keep: (x, y, z) => y < .0325 }, () => hand(k));
def('glove_box', { n: 70, tris: 800, ground: false }, gloveBox);
const ghostHead = () => { const H = headF('m'), S = bodyF('m'); free('#000000', (x, y, z) => H(x, y, z), [-.09, 1.55, -.12], [.09, 1.79, .12], { ghost: true, g: 'ghost' }); };
const heavy = { dreads: 3600, braids: 2800, curlymop: 4000, curly: 3200, afro: 4200, crop: 1300, wedge: 500, shoulder: 3400, long70: 3400 };
for (const k in HAIR) def('hair_' + k, { n: k === 'dreads' ? 120 : 104, tris: heavy[k] || 3000, ground: false, err: .02, reach: .02, ao: .45 }, () => { ghostHead(); HAIR[k](); });
for (const k in BEARD) def('beard_' + k, { n: 90, tris: k === 'full' ? 1500 : 700, ground: false, err: .012, reach: .02, ao: .4 }, () => { ghostHead(); beard(k); });
def('helmet', { n: 110, tris: 3000, ground: false, err: .006 }, helmetF);
props(def);
// ---------- work on two cores
const HERE = fileURLToPath(import.meta.url), KEEP = '/tmp/gl-models'; if (isMainThread) { fs.mkdirSync(KEEP, { recursive: true }); const arg = process.argv.slice(2), all = Object.keys(M), hit = k => arg.some(a => a.endsWith('*') ? k.startsWith(a.slice(0, -1)) : a === k), file = k => `${KEEP}/${k}.json`, list = all.filter(k => arg.includes('all') || hit(k) || !fs.existsSync(file(k))); let i = 0; const t0 = Date.now();
  await Promise.all([0, 1].map(() => new Promise((ok, no) => { const w = new Worker(HERE); const next = () => i < list.length ? w.postMessage(list[i++]) : (w.terminate(), ok()); w.on('message', ([k, m, err, ms]) => { if (err) console.log('PROBLEM', k, err); else { fs.writeFileSync(file(k), JSON.stringify(m)); console.log(k, m.idx.length / 3, 'tris', ms + ' ms'); } next(); }); w.on('error', no); next(); })));
  const done = {}; for (const k of all) if (fs.existsSync(file(k))) done[k] = JSON.parse(fs.readFileSync(file(k))); const b = await pack(done); fs.writeFileSync(path.join(path.dirname(HERE), '../models.bin'), b); console.log(Object.keys(done).length, 'models', Math.round(b.length / 1024) + ' KB', ((Date.now() - t0) / 1000).toFixed(1) + ' s'); }
else parentPort.on('message', async k => { const t = Date.now(); try { const m = await sculpt(...M[k]), x = M[k][1].extra?.(); if (x) { const b = m.pos.length / 3; for (const q of ['pos', 'nor', 'col', 'mat']) for (const v of x[q]) m[q].push(v); for (const i of x.idx) m.idx.push(i + b); } parentPort.postMessage([k, m, null, Date.now() - t]); } catch (e) { parentPort.postMessage([k, null, e.stack.split('\n').slice(0, 4).join(' ')]); } });
