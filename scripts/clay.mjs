// Clay for people: distance shapes that melt together, each with a ball round it so that far pieces cost nothing.
const { min, max, abs, sqrt, sin, cos, hypot, atan2, PI } = Math;
export const clamp = (x, a = 0, b = 1) => min(b, max(a, x)), mix = (a, b, t) => a + (b - a) * t, step = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const smin = (a, b, k) => { const h = clamp(.5 + .5 * (a - b) / k); return mix(a, b, h) - k * h * (1 - h); }, smax = (a, b, k) => -smin(-a, -b, k);
const rot = (rx, ry, rz) => { const a = cos(rx), b = sin(rx), c = cos(ry), d = sin(ry), e = cos(rz), f = sin(rz); return [c * e, -c * f, d, a * f + b * e * d, a * e - b * f * d, -b * c, b * f - a * e * d, b * e + a * f * d, a * c]; };
const P = (f, c, R, k) => ({ f, c, R, k });
/** egg: centre, radii, turn, own softness */
export const E = ([x, y, z], [a, b, d], R = [0, 0, 0], k) => { const m = rot(...R), t = R[0] || R[1] || R[2], s = min(a, b, d); return P((p, q, r) => { p -= x; q -= y; r -= z; if (t) { const u = m[0] * p + m[3] * q + m[6] * r, v = m[1] * p + m[4] * q + m[7] * r; r = m[2] * p + m[5] * q + m[8] * r; p = u; q = v; } const k0 = hypot(p / a, q / b, r / d), k1 = hypot(p / a / a, q / b / b, r / d / d); return k1 < 1e-6 ? -s : k0 * (k0 - 1) / k1; }, [x, y, z], max(a, b, d), k); };
/** round bar from A to B */
export const C = (A, B, r1, r2 = r1, k) => { const [x, y, z] = A, u = B[0] - x, v = B[1] - y, w = B[2] - z, l = u * u + v * v + w * w || 1e-9; return P((p, q, s) => { p -= x; q -= y; s -= z; const t = clamp((p * u + q * v + s * w) / l); return hypot(p - u * t, q - v * t, s - w * t) - mix(r1, r2, t); }, [x + u / 2, y + v / 2, z + w / 2], sqrt(l) / 2 + max(r1, r2), k); };
/** curve of round bars; r may be a list */
export const L = (pts, r, k) => pts.slice(1).map((p, i) => C(pts[i], p, Array.isArray(r) ? r[i] : r, Array.isArray(r) ? r[i + 1] : r, k));
/** soft box */
export const B = ([x, y, z], [w, h, d], r, R = [0, 0, 0], k) => { const m = rot(...R), a = w / 2 - r, b = h / 2 - r, e = d / 2 - r; return P((p, q, s) => { p -= x; q -= y; s -= z; const u = abs(m[0] * p + m[3] * q + m[6] * s) - a, v = abs(m[1] * p + m[4] * q + m[7] * s) - b, o = abs(m[2] * p + m[5] * q + m[8] * s) - e; return hypot(max(u, 0), max(v, 0), max(o, 0)) + min(max(u, v, o), 0) - r; }, [x, y, z], hypot(w, h, d) / 2, k); };
export const F = (f, c, R, k) => P(f, c, R, k);
/** melt together */
export const U = (k, ...list) => { list = list.flat(9); const n = list.length; return (x, y, z) => { let d = 1e9; for (let i = 0; i < n; i++) { const o = list[i], c = o.c, q = sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - o.R, K = o.k ?? k; if (q > d + K && q > .004) continue; const v = o.f(x, y, z); if (d > 1e8) d = v; else d = smin(d, v, K); } return d; }; };
/** a tube along y whose oval changes with height: rows of [y, half width, half depth, middle z, corner 2..4] */
export const loft = T => { const n = T.length; return (x, y, z) => { let i = 0; while (i < n - 2 && y > T[i + 1][0]) i++; const A = T[i], D = T[i + 1], t = clamp((y - A[0]) / (D[0] - A[0])), s = t * t * (3 - 2 * t) * .5 + t * .5, a = mix(A[1], D[1], s), b = mix(A[2], D[2], s), c = mix(A[3], D[3], s), e = mix(A[4] ?? 2, D[4] ?? 2, s), q = (abs(x / a) ** e + abs((z - c) / b) ** e) ** (1 / e); const l = hypot(x, z - c) || 1e-6; return q < 1e-4 ? -min(a, b) : (q - 1) * l / q * .92; }; };
