// The places. Each entry builds its set once and tells its light, air and look. Shared parts (bowl, pitch, floods, surf …) come from stage.js.
import * as T from 'three';
import { bowl, pitch, blades, goal, nightSky, PU, GU, box, plain, col } from './stage.js';
/** surroundings that gold and skin mirror: a dark room with a few bright windows. L: [[colour, strength, w, h, x, y, z]…] */
const envOf = (base, L) => e => { e.background = col(base); for (const [c, k, w, h, x, y, z] of L) { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: col(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); } };
const nightEnv = envOf('#0a120e', [['#ffdca0', 16, 9, 6, -17, 20, -30], ['#ffdca0', 16, 9, 6, 17, 20, -30], ['#ffd08a', 13, 12, 8, -30, 18, 12], ['#cfe0ff', 8, 12, 8, 30, 20, 6], ['#ffe2b0', 9, 14, 6, 0, 22, 32], ['#33502a', 1.2, 90, 90, 0, -14, 0], ['#2a3330', 1.6, 80, 14, 0, 4, -44], ['#2a3330', 1.6, 80, 14, 0, 4, 44]]);
const night = { key: ['#ffd6a0', 3.3, [-9, 15, 11]], rim: ['#a8c6ff', 2.6, [7, 11, -14]], sky: ['#8fa6b0', '#1c2614', .42], env: .5, span: 9 };
let arena; const field = () => { arena ||= {}; const g = new T.Group(); arena.bowl ||= bowl(); arena.pitch ||= pitch(); arena.blades ||= blades(); arena.sky ||= nightSky(); arena.goals ||= [goal(-52.5), goal(52.5)]; return g; };
const stadium = (o = {}) => () => { const g = field(), parts = [arena.bowl, arena.pitch, arena.blades, arena.sky, ...arena.goals]; return { g, book: true, fans: true, light: night, haze: ['#0a100c', .0036], look: { bloom: .07, exp: 1 }, ap: .55, envScene: nightEnv, opt() { for (const p of parts) g.add(p); PU.uWet.value = o.wet || 0; PU.uSnow.value = o.snow || 0; GU.uLen.value = 1; PU.uGr.value.set('#ffffff'); }, ...o.more }; };
export const PLACES = { stadium: stadium() };
