// The sculpted models (made by scripts/models.mjs) and the one natural material that they all share: skin, fur, wood, stone, metal, light.
import * as T from 'three'; import { MeshoptDecoder } from 'meshoptimizer/decoder';
const cache = {}; let small3;
/** loads everything once; tells how far it is */
export async function loadModels(url, onPart) {
  const r = await fetch(url); if (!r.ok) throw new Error('models'); const size = +r.headers.get('content-length') || 8e5, parts = []; let got = 0; if (r.body) for (const rd = r.body.getReader(); ;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onPart?.(Math.min(1, got / size)); } else parts.push(new Uint8Array(await r.arrayBuffer())); const b = new Uint8Array(parts.reduce((a, p) => a + p.length, 0)); let at = 0; for (const p of parts) { b.set(p, at); at += p.length; } await MeshoptDecoder.ready;
  const n = new DataView(b.buffer).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), base = 4 + n;
  for (const [k, [nv, ni, lim, off, lv, li]] of Object.entries(head)) { const V = new Uint8Array(nv * 20), I = new Uint8Array(ni * 4); MeshoptDecoder.decodeVertexBuffer(V, nv, 20, b.subarray(base + off, base + off + lv)); MeshoptDecoder.decodeIndexBuffer(I, ni, 4, b.subarray(base + off + lv, base + off + lv + li)); const v = new DataView(V.buffer), pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), col = new Uint8Array(nv * 4), mt = new Uint8Array(nv * 4); for (let i = 0; i < nv; i++) { for (let q = 0; q < 3; q++) { pos[i * 3 + q] = v.getInt16(i * 20 + q * 2, true) / 32767 * lim; nor[i * 4 + q] = v.getInt8(i * 20 + 8 + q); } for (let q = 0; q < 4; q++) { col[i * 4 + q] = V[i * 20 + 12 + q]; mt[i * 4 + q] = V[i * 20 + 16 + q]; } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(nor, 4), 3, 0, true)); g.setAttribute('aCol', new T.BufferAttribute(col, 4, true)); g.setAttribute('aMat', new T.BufferAttribute(mt, 4, true)); const ix = new Uint32Array(I.buffer); g.setIndex(new T.BufferAttribute(nv < 65536 ? new Uint16Array(ix) : ix, 1)); g.computeBoundingBox(); g.computeBoundingSphere(); cache[k] = g; }
}
export const shape = k => cache[k] || cache.chunk, names = () => Object.keys(cache);
const paints = {}; /** the main colours of a model, for its broken pieces */
export const paint = k => { if (paints[k]) return paints[k]; const a = shape(k).attributes.aCol.array, seen = {}; for (let i = 0; i < a.length; i += 28) { const h = (a[i] >> 4 << 20 | a[i + 1] >> 4 << 12 | a[i + 2] >> 4 << 4) + 0x080808; seen[h] = (seen[h] || 0) + 1; } return paints[k] = Object.entries(seen).sort((x, y) => y[1] - x[1]).slice(0, 5).map(e => +e[0]); };
const hx = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
/** the same model in other colours; map is [['#old', '#new'], ...], near shades follow */
export const dyed = (k, map) => { const g = shape(k).clone(), a = g.attributes.aCol.array = shape(k).attributes.aCol.array.slice(), M = map.map(([x, y]) => [hx(x), hx(y)]); for (let i = 0; i < a.length; i += 4) for (const [x, y] of M) { if (Math.abs(a[i] - x[0]) + Math.abs(a[i + 1] - x[1]) + Math.abs(a[i + 2] - x[2]) < 80) { for (let q = 0; q < 3; q++) a[i + q] = Math.max(0, Math.min(255, y[q] + a[i + q] - x[q])); break; } } g.attributes.aCol.needsUpdate = true; return g; };
/** soft tileable 3D noise, shared by all surfaces */
export const grain = () => { if (small3) return small3; const N = 32, r = new Float32Array(N ** 3).map(() => Math.random()), out = new Uint8Array(N ** 3), at = (i, j, k) => r[((k + N) % N * N + (j + N) % N) * N + (i + N) % N]; for (let k = 0; k < N; k++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) out[(k * N + j) * N + i] = 255 * (at(i, j, k) * .5 + (at(i + 1, j, k) + at(i - 1, j, k) + at(i, j + 1, k) + at(i, j - 1, k) + at(i, j, k + 1) + at(i, j, k - 1)) / 12); small3 = new T.Data3DTexture(out, N, N, N); small3.format = T.RedFormat; small3.minFilter = small3.magFilter = T.LinearFilter; small3.wrapS = small3.wrapT = small3.wrapR = T.RepeatWrapping; small3.unpackAlignment = 1; small3.needsUpdate = true; return small3; };
// the whole world curls away like the top of a ball. Shadows use the uncurled places, so they still fit.
export const bend = { value: new T.Vector2(0, .0013) }, CURL_HEAD = 'uniform vec2 uBend;\n', CURL = '#include <project_vertex>\n { float bz = max(0., -mvPosition.z - 8.); mvPosition.y -= bz * bz * uBend.y; mvPosition.x += bz * bz * uBend.x; gl_Position = projectionMatrix * mvPosition; }';
export const curl = m => { const old = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { old?.call(m, s, r); s.uniforms.uBend = bend; s.vertexShader = CURL_HEAD + s.vertexShader.replace('#include <project_vertex>', CURL); }; return m; };
/** mist: 0 for things on the road, more for scenery, so that the road stays clear */
export function natural(key, { mist = 0, fine = true } = {}) {
  const m = new T.MeshStandardMaterial({ roughness: 1, metalness: 1 }), U = { uGrain: { value: grain() }, uGlow: natural.glow, uMistC: natural.mist, uMist: { value: mist } }; m.defines = fine ? { FINE: 1 } : {};
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = 'attribute vec4 aCol, aMat; varying vec4 vCol, vMat; varying vec3 vObj;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vCol = aCol; vMat = aMat; vObj = position;');
    s.fragmentShader = `uniform highp sampler3D uGrain; uniform float uGlow, uMist; uniform vec3 uMistC; varying vec4 vCol, vMat; varying vec3 vObj;
float gr(vec3 p) { return texture(uGrain, p).r - .5; }
float relief(vec3 p, float k) { // how high the surface stands, for each kind of material
  if (k < .5) return 0.; if (k < 1.5) return (gr(p * vec3(1.1, 1.9, 1.1)) * .9 + gr(p * vec3(2.6, 4.2, 2.6)) * .55) * .0085; // skin
  if (k < 2.5) return (gr(p * vec3(4., 1.2, 4.)) + gr(p * vec3(8., 2.6, 8.)) * .6) * .009; // fur
  if (k < 3.5) return (gr(p * vec3(2.6, 1.1, 2.)) + gr(p * vec3(6., 2.4, 3.)) * .5) * .008; // feathers
  if (k < 4.5) return (gr(p * vec3(1.3, 3.4, 3.4)) + gr(p * vec3(2., 7., 7.)) * .5) * .012; // wood
  if (k < 5.5) return (gr(p * 1.4) + gr(p * 4.) * .55) * .02; // stone
  if (k < 6.5) return (gr(p * vec3(1.4, 7., 7.)) + gr(p * vec3(7., 2., 7.))) * .02; // straw
  if (k < 7.5) return sin(p.x * 210.) * sin((p.y + p.z) * 210.) * .0011 + gr(p * 2.) * .003; // cloth
  if (k < 8.5) return gr(p * 3.) * .014; if (k < 9.5) return gr(p * .9) * .006; if (k < 10.5) return gr(p * vec3(.6, 9., .6)) * .002; return gr(p * 5.) * .003; }
` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
 float kind = floor(vMat.w * 15.94 + .5), ao = clamp(vCol.a, 0., 1.); vec3 base = pow(clamp(vCol.rgb, 0., 1.), vec3(2.2)); base *= mix(vec3(1.), vec3(.88, .84, .9), 1. - ao);
#ifdef FINE
 base *= 1. + gr(vObj * 1.7) * .22 * step(.5, kind);
#endif
 diffuseColor.rgb *= base * mix(.42, 1., ao);`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vMat.x + (1. - ao) * .25, .04, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clamp(vMat.y, 0., 1.);').replace('#include <normal_fragment_maps>', `#ifdef FINE
 if (kind > .5) { float far = length(vViewPosition), h = relief(vObj, kind) * smoothstep(34., 10., far); vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1); vec3 gd = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) / max(abs(det), 1e-9); float gl = dot(gd, gd); if (gl > 0. && gl < 1e6) normal = normalize(normal - gd * min(1., 1.6 / sqrt(gl))); }
#endif`).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += base * clamp(vMat.z, 0., 1.) * uGlow;').replace('#include <opaque_fragment>', `{ float rim = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 4.); outgoingLight += base * rim * .25 * step(.5, kind) * (1. - metalnessFactor); } outgoingLight = mix(outgoingLight, uMistC, uMist); if (!(dot(outgoingLight, vec3(1.)) < 400.)) outgoingLight = diffuseColor.rgb;\n#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'natural' + key + fine; return curl(m);
}
natural.glow = { value: 3.2 }; natural.mist = { value: new T.Color('#fff') };
