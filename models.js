// The sculpted models (made by scripts/models.mjs) and the natural material of all props: wood, stone, gold, cloth, light. No environment map is needed: a painted studio is reflected.
import * as T from 'three'; import { MeshoptDecoder } from './node_modules/meshoptimizer/meshopt_decoder.module.js';
const cache = {}; let small3;
export async function loadModels(url = 'models.bin') {
  if (cache.loaded) return; const r = await fetch(url); if (!r.ok) throw new Error('models'); const b = new Uint8Array(await r.arrayBuffer()); await MeshoptDecoder.ready;
  const n = new DataView(b.buffer).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), base = 4 + n;
  for (const [k, [nv, ni, lim, off, lv, li]] of Object.entries(head)) { const V = new Uint8Array(nv * 20), I = new Uint8Array(ni * 4); MeshoptDecoder.decodeVertexBuffer(V, nv, 20, b.subarray(base + off, base + off + lv)); MeshoptDecoder.decodeIndexBuffer(I, ni, 4, b.subarray(base + off + lv, base + off + lv + li)); const v = new DataView(V.buffer), pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), col = new Uint8Array(nv * 4), mt = new Uint8Array(nv * 4); for (let i = 0; i < nv; i++) { for (let q = 0; q < 3; q++) { pos[i * 3 + q] = v.getInt16(i * 20 + q * 2, true) / 32767 * lim; nor[i * 4 + q] = v.getInt8(i * 20 + 8 + q); } for (let q = 0; q < 4; q++) { col[i * 4 + q] = V[i * 20 + 12 + q]; mt[i * 4 + q] = V[i * 20 + 16 + q]; } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(nor, 4), 3, 0, true)); g.setAttribute('aCol', new T.BufferAttribute(col, 4, true)); g.setAttribute('aMat', new T.BufferAttribute(mt, 4, true)); const ix = new Uint32Array(I.buffer); g.setIndex(new T.BufferAttribute(nv < 65536 ? new Uint16Array(ix) : ix, 1)); g.computeBoundingBox(); g.computeBoundingSphere(); cache[k] = g; }
  Object.defineProperty(cache, 'loaded', { value: true, enumerable: false });
}
const ALIAS = { cupSilver: ['cup', [['#e0ac45', '#c3cad2'], ['#17362a', '#20242b']]] };
export const shape = k => { if (!cache[k] && ALIAS[k]) Object.defineProperty(cache, k, { value: dyed(...ALIAS[k]) }); if (!cache[k]) throw new Error('no model ' + k); return cache[k]; }, has = k => !!cache[k], names = () => [...Object.keys(cache), ...Object.keys(ALIAS)].filter(k => !/^(body_|head_|hair_|beard_|hand_|lid$|glove_box|helmet$)/.test(k));
const hx = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
/** the same model in other colours; map is [['#old', '#new'], ...], near shades follow */
export const dyed = (k, map) => { const g = shape(k).clone(), a = shape(k).attributes.aCol.array.slice(), M = map.map(([x, y]) => [hx(x), hx(y)]); for (let i = 0; i < a.length; i += 4) for (const [x, y] of M) { if (Math.abs(a[i] - x[0]) + Math.abs(a[i + 1] - x[1]) + Math.abs(a[i + 2] - x[2]) < 80) { for (let q = 0; q < 3; q++) a[i + q] = Math.max(0, Math.min(255, y[q] + a[i + q] - x[q])); break; } } g.setAttribute('aCol', new T.BufferAttribute(a, 4, true)); return g; };
/** soft tileable 3D noise, shared by all surfaces; the same on every machine */
export const grain = () => { if (small3) return small3; let s = 7; const rnd = () => (s = Math.imul(s, 1103515245) + 12345 >>> 0) / 4294967296, N = 32, r = new Float32Array(N ** 3).map(rnd), out = new Uint8Array(N ** 3), at = (i, j, k) => r[((k + N) % N * N + (j + N) % N) * N + (i + N) % N]; for (let k = 0; k < N; k++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) out[(k * N + j) * N + i] = 255 * (at(i, j, k) * .5 + (at(i + 1, j, k) + at(i - 1, j, k) + at(i, j + 1, k) + at(i, j - 1, k) + at(i, j, k + 1) + at(i, j, k - 1)) / 12); small3 = new T.Data3DTexture(out, N, N, N); small3.format = T.RedFormat; small3.minFilter = small3.magFilter = T.LinearFilter; small3.wrapS = small3.wrapT = small3.wrapR = T.RepeatWrapping; small3.unpackAlignment = 1; small3.needsUpdate = true; return small3; };
/** how bright the painted studio is that gold, bronze and gloss reflect; the stage may dim it */
export const studio = { value: 1 };
export const STUDIO = `uniform float uStudio;
vec3 studio(vec3 r) { // warm softbox to the right, cool strip to the left, dark floor, thin glowing horizon
  vec3 c = mix(vec3(.035, .03, .026), vec3(.34, .35, .38), smoothstep(-.1, 1., r.y)); c += vec3(1., .74, .45) * .42 * exp(-r.y * r.y * 60.); c += vec3(1.25, 1.08, .84) * 1.9 * smoothstep(.72, .95, dot(r, vec3(.55, .62, .56))); c += vec3(.62, .76, 1.) * 1.1 * smoothstep(.8, .96, dot(r, vec3(-.86, .3, .41))); return c * uStudio; }
`;
let one; /** the one material of all props. glow: brightness of lamps */
export function natural(key = '', { fine = true } = {}) {
  if (!key && fine && one) return one; const m = new T.MeshStandardMaterial({ roughness: 1, metalness: 1 }), U = { uGrain: { value: grain() }, uGlow: natural.glow, uStudio: studio };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = 'attribute vec4 aCol, aMat; varying vec4 vCol, vMat; varying vec3 vObj;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vCol = aCol; vMat = aMat; vObj = position;');
    s.fragmentShader = `#undef USE_ENVMAP
uniform highp sampler3D uGrain; uniform float uGlow; varying vec4 vCol, vMat; varying vec3 vObj;
${STUDIO}float gr(vec3 p) { return texture(uGrain, p).r - .5; }
vec4 grainOf(float k) { // how rough each kind of material is: stretch x y z, strength
  if (k < 1.5) return vec4(6., 9., 6., .14); if (k < 2.5) return vec4(14., 4., 14., .5); if (k < 3.5) return vec4(9., 4., 7., .3); if (k < 4.5) return vec4(5., 1., 5., .3); if (k < 5.5) return vec4(5., 5., 5., .5); if (k < 6.5) return vec4(3., 14., 14., .6); if (k < 7.5) return vec4(14., 14., 14., .3); if (k < 8.5) return vec4(5., 5., 5., .4); if (k < 9.5) return vec4(2., 2., 2., .2); if (k < 10.5) return vec4(1., 18., 1., .12); if (k < 11.5) return vec4(8., 8., 8., .1); if (k < 12.5) return vec4(9., 9., 9., .42); return vec4(1., 1., 1., 0.); } // 12 leather, 13 marble
` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
 float kind = floor(vMat.w * 15.94 + .5), ao = clamp(vCol.a, 0., 1.); vec3 base = pow(clamp(vCol.rgb, 0., 1.), vec3(2.2));
 if (kind > .5) base *= 1. + gr(vObj * 1.7) * .22;
 if (kind > 12.5) { float v = abs(gr(vObj * .55) + .5 * gr(vObj * 1.3 + .3) + .2 * gr(vObj * 4.)); base = mix(base * (.7 + 1.2 * gr(vObj * .4 + .5)), vec3(.62, .5, .3), smoothstep(.035, .0, v) * .75); }
 diffuseColor.rgb *= base * mix(.38, 1., ao);`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vMat.x + (1. - ao) * .25, .04, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clamp(vMat.y, 0., 1.);').replace('#include <normal_fragment_maps>', 'if (kind > .5) { vec4 q = grainOf(kind); vec3 p = vObj * q.xyz; normal = normalize(normal + vec3(gr(p) + .6 * gr(p * 2.7), gr(p.zxy + .37) + .6 * gr(p.zxy * 2.7 + .2), 0.) * q.w * smoothstep(26., 5., length(vViewPosition))); }').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += base * clamp(vMat.z, 0., 1.) * uGlow;').replace('#include <opaque_fragment>', `{ vec3 V = normalize(vViewPosition); float fr = pow(1. - clamp(dot(normal, V), 0., 1.), 4.), sh = metalnessFactor > .4 ? 1. : (.05 + .5 * fr) * smoothstep(.6, .1, roughnessFactor); if (sh > .004) outgoingLight += studio(reflect(-V, normal)) * mix(vec3(1.), base * 1.25, metalnessFactor) * sh * mix(.35, 1., ao); outgoingLight += base * fr * .12 * step(.5, kind) * (1. - metalnessFactor); } if (!(dot(outgoingLight, vec3(1.)) < 400.)) outgoingLight = diffuseColor.rgb;\n#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'natural5' + key + fine; if (!key && fine) one = m; return m;
}
natural.glow = { value: 3.2 };
