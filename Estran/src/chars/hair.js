// Coiffures : grandes mèches larges et pointues, posées sur le crâne en coordonnées de tête (azimut, élévation, rayon).
// Chaque coupe est d'abord une silhouette ; le trait à l'encre suit le bord des mèches (attribut `e`), l'ombre suit la masse entière.
const C = [0, 1.490, -0.017], R = [0.1105, 0.1335, 0.1165], D2R = Math.PI / 180;
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const nrm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const HEAD_C = C, HEAD_R = R;
export const onHead = (az, el, r = 1) => { const a = az * D2R, e = el * D2R, ce = el >= 0 ? Math.cos(e) : 1 - (1 - Math.cos(e)) * .30; return [C[0] + R[0] * r * Math.sin(a) * ce, C[1] + R[1] * r * Math.sin(e), C[2] + R[2] * r * Math.cos(a) * ce]; };
const nAt = p => { const y = p[1] - C[1]; return nrm([(p[0] - C[0]) / (R[0] * R[0]), (y > 0 ? y : y * .25) / (R[1] * R[1]), (p[2] - C[2]) / (R[2] * R[2])]); };
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const cr = (P, t) => { const n = P.length - 1, x = Math.min(t * n, n - 1e-6), i = Math.floor(x), f = x - i, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n, i + 2)]; return [0, 1, 2].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f * f * f)); };

export class HairB {
  constructor(lod) { this.lod = lod; this.p = []; this.n = []; this.b = []; this.t = []; this.e = []; this.rn = []; this.inn = []; this.i = []; this.part = []; this.bones = []; this.cur = 8; this.bone = 4; this.k = 0; }
  vert(p, n, bend = 0, t = 0, e = 0, inner = 0, rnd = 0) { this.p.push(p[0], p[1], p[2]); this.n.push(n[0], n[1], n[2]); this.b.push(bend); this.t.push(t); this.e.push(e); this.inn.push(inner); this.rn.push(rnd); this.part.push(this.cur); this.bones.push(this.bone); return this.b.length - 1; }
  /** Mèche. path : [[az, el, r, dx, dy, dz], …] ou {x:[…]} pour un point libre ; w : demi-largeur (m).
   *  o.root largeur relative à la racine, o.p forme de la pointe, o.th épaisseur, o.wrap épouse le crâne, o.bend souplesse au vent */
  lock(path, w, o = {}) {
    const hat = this.hat, P = path.map(q => Array.isArray(q) ? add(onHead(q[0], hat && this.cur === 8 ? Math.min(q[1], hat) : q[1], hat && this.cur === 8 && q[1] > hat ? Math.min(q[2] ?? 1.05, 1.06) : (q[2] ?? 1.05)), [q[3] || 0, q[4] || 0, q[5] || 0]) : q.x);
    const S = this.lod ? (o.seg ? Math.ceil(o.seg * .6) : 5) : (o.seg || 11), top = this.lod ? 3 : 5, rnd = (Math.sin(++this.k * 12.9898) * 43758.5453) % 1; const th = o.th ?? .34, root = o.root ?? .62, pw = o.p ?? 2.3, tipR = o.tip ?? 0; const rows = [], Q = [];
    for (let s = 0; s <= S; s++) { const t = s / S; let q = cr(P, t); if (!o.free) { const d = [(q[0] - C[0]) / R[0], (q[1] - C[1]) / R[1], (q[2] - C[2]) / R[2]], l = Math.hypot(...d), m = 1.03; if (l < m && q[1] > 1.44) q = [C[0] + d[0] * m / l * R[0], C[1] + d[1] * m / l * R[1], C[2] + d[2] * m / l * R[2]]; } Q.push(q); }
    let up = o.up ? nrm(o.up) : nAt(Q[0]), len = 0; for (let s = 1; s <= S; s++) len += Math.hypot(Q[s][0] - Q[s - 1][0], Q[s][1] - Q[s - 1][1], Q[s][2] - Q[s - 1][2]);
    for (let s = 0; s <= S; s++) {
      const t = s / S, q = Q[s], a = Q[Math.max(0, s - 1)], b = Q[Math.min(S, s + 1)], dir = nrm([b[0] - a[0], b[1] - a[1], b[2] - a[2]]); const ref = o.up ? nrm(o.up) : nAt(q); up = nrm(mix(up, ref, o.free ? .15 : .7)); const sd = nrm(cross(dir, up)); up = nrm(cross(sd, dir));
      const pr = o.prof ? o.prof(t) : (root + (1 - root) * Math.sin(Math.min(1, t / .42) * Math.PI / 2)) * Math.pow(Math.max(0, 1 - Math.pow(t, pw)), .85) + tipR * t; const ww = w * pr, d = [(q[0] - C[0]) / R[0], (q[1] - C[1]) / R[1], (q[2] - C[2]) / R[2]], lift = Math.hypot(...d); const wrap = (o.wrap ?? 1) * Math.max(0, 1 - Math.max(0, lift - 1.05) / .55) / (.23 * Math.max(1, lift)); const bend = (o.bend ?? 1) * t * t * Math.min(1, len / .20); const row = [];
      for (let j = 0; j < top; j++) { const e = -1 + 2 * j / (top - 1), h = Math.pow(Math.max(0, 1 - e * e), .62) * ww * th, y = h - e * ww * e * ww * wrap; row.push(this.vert(add(add(q, sd, e * ww), up, y), nrm(add(mix([0, 0, 0], sd, e * 1.15), up, 1.02 - Math.abs(e) * .55)), bend, t, e * .999, 0, rnd)); }
      if (o.solid ?? o.free) for (let j = top - 2; j > 0; j--) { const e = -1 + 2 * j / (top - 1), h = -Math.pow(Math.max(0, 1 - e * e), .62) * ww * th; row.push(this.vert(add(add(q, sd, e * ww), up, h), nrm(add(mix([0, 0, 0], sd, e * 1.15), up, -1.02 + Math.abs(e) * .55)), bend, t, e * .999, 0, rnd)); }
      else for (let j = 0; j < 2; j++) { const e = j ? -.72 : .72, y = -.10 * ww * th - .0012 - e * ww * e * ww * wrap; row.push(this.vert(add(add(q, sd, e * ww), up, y), nrm(add(mix([0, 0, 0], sd, e * .5), up, -1)), bend, t, 0, 1, rnd)); }
      rows.push(row);
    }
    const K = rows[0].length; for (let s = 0; s < S; s++) for (let j = 0; j < K; j++) { const j2 = (j + 1) % K, A = rows[s], B = rows[s + 1]; this.i.push(A[j], A[j2], B[j], A[j2], B[j2], B[j]); } 
    if (o.cap) for (const r of [rows[0], rows[S]]) for (let j = 1; j < K - 1; j++) this.i.push(r[0], r[j], r[j + 1]);
    return Q[S];
  }
  // pointe pleine : cône aplati qui part du crâne ; b = [az, el, r] de la pointe
  spike(az, el, b, w, o = {}) {
    const A = onHead(az, el, .90), T = onHead(...b), M = add(mix(A, T, .5), nAt(A), o.arc ?? .012), S = this.lod ? 4 : 8, K = this.lod ? 6 : 10, rows = [], rnd = Math.abs(Math.sin(++this.k * 12.9898) * 43758.5453) % 1; const q = t => mix(mix(A, M, t), mix(M, T, t), t);
    for (let s = 0; s <= S; s++) { const t = s / S, c = q(t), d = nrm(add(q(Math.min(1, t + .02)), q(Math.max(0, t - .02)), -1)), ref = Math.abs(d[1]) > .93 ? [0, 0, -1] : [0, 1, 0], sd = nrm(cross(d, ref)), up = cross(sd, d), rr = w * Math.pow(1 - t, o.p ?? .82), row = []; for (let j = 0; j < K; j++) { const a = j / K * Math.PI * 2, m = add(add([0, 0, 0], sd, Math.cos(a)), up, Math.sin(a) * (o.flat ?? .72)); row.push(this.vert(add(c, m, rr), nrm(add(add(m, [0, 0, 0]), d, .35)), (o.bend ?? .7) * t * t, .15 + t * .85, j % (K / 2) === 0 && !o.smooth ? .0 : 0, 0, rnd)); } rows.push(row); }
    for (let s = 0; s < S; s++) for (let j = 0; j < K; j++) { const j2 = (j + 1) % K; this.i.push(rows[s][j], rows[s][j2], rows[s + 1][j], rows[s][j2], rows[s + 1][j2], rows[s + 1][j]); }
  }
  // éventail de mèches de az0 à az1 ; f(az, u, i) -> [chemin, largeur, options]
  fan(az0, az1, n, f) { for (let i = 0; i < n; i++) { const u = n > 1 ? i / (n - 1) : .5, az = az0 + (az1 - az0) * u; const r = f(az, u, i); this.lock(r[0], r[1], r[2]); } }
  // calotte au-dessus de la ligne de cheveux
  cap(line, r = 1.035, o = {}) {
    const A = this.lod ? 18 : 36, E = this.lod ? 5 : 9, rows = [];
    for (let e = -1; e <= E; e++) { const row = []; for (let a = 0; a < A; a++) { const az = a / A * 360, h = line(az > 180 ? az - 360 : az), el = h + (90 - h) * Math.max(e, 0) / E, q = onHead(az, el, e < 0 ? .97 : r + (o.bump ? o.bump * Math.sin(az * D2R * 9) * Math.cos(el * D2R) : 0)); row.push(this.vert(q, nAt(q), 0, o.t ?? .12, 0, 0, .5)); } rows.push(row); }
    for (let e = 0; e < rows.length - 1; e++) for (let a = 0; a < A; a++) { const b = (a + 1) % A; this.i.push(rows[e][a], rows[e][b], rows[e + 1][a], rows[e][b], rows[e + 1][b], rows[e + 1][a]); }
  }
  // nuage de boules (afro, chignons) : le trait passe là où deux boules se touchent
  cloud(balls, seg = 14, bend = 0) { const E = this.lod ? 5 : seg >> 1, A = this.lod ? 8 : seg; balls.forEach(([c, r], bi) => { const s0 = this.b.length; for (let e = 0; e <= E; e++) for (let a = 0; a < A; a++) { const t = e / E * Math.PI, f = a / A * Math.PI * 2, n = [Math.sin(t) * Math.sin(f), Math.cos(t), Math.sin(t) * Math.cos(f)], q = add(c, n, r); let sd = 1; balls.forEach(([c2, r2], j) => { if (j !== bi) sd = Math.min(sd, (Math.hypot(q[0] - c2[0], q[1] - c2[1], q[2] - c2[2]) - r2) / r2); }); this.vert(q, n, bend, .3, Math.max(-1, Math.min(1, 1 - Math.max(0, sd) * 1.6)) * .999, 0, bi * .37 % 1); } for (let e = 0; e < E; e++) for (let a = 0; a < A; a++) { const q = s0 + e * A + a, w = s0 + e * A + (a + 1) % A; this.i.push(q, q + A, w, w, q + A, w + A); } }); }
  ball(c, r, seg = 12, bend = 0) { const E = this.lod ? 5 : seg >> 1, A = this.lod ? 7 : seg, s0 = this.b.length, rr = Array.isArray(r) ? r : [r, r, r]; for (let e = 0; e <= E; e++) for (let a = 0; a < A; a++) { const t = e / E * Math.PI, f = a / A * Math.PI * 2, n = [Math.sin(t) * Math.sin(f), Math.cos(t), Math.sin(t) * Math.cos(f)]; this.vert([c[0] + n[0] * rr[0], c[1] + n[1] * rr[1], c[2] + n[2] * rr[2]], nrm([n[0] / rr[0], n[1] / rr[1], n[2] / rr[2]]), bend, .3); } for (let e = 0; e < E; e++) for (let a = 0; a < A; a++) { const q = s0 + e * A + a, w = s0 + e * A + (a + 1) % A; this.i.push(q, q + A, w, w, q + A, w + A); } }
  tube(pts, r, o = {}) { const K = this.lod ? 5 : 8, rows = []; pts.forEach((q, s) => { const cl = o.closed, n = pts.length, a = cl ? pts[(s - 1 + n) % n] : pts[Math.max(0, s - 1)], b = cl ? pts[(s + 1) % n] : pts[Math.min(n - 1, s + 1)], d = nrm([b[0] - a[0], b[1] - a[1], b[2] - a[2]]); const u = Math.abs(d[1]) > .9 ? [0, 0, 1] : [0, 1, 0], x = nrm(cross(d, u)), y = cross(x, d), rr = typeof r === 'function' ? r(s / (n - 1)) : r, row = []; for (let j = 0; j < K; j++) { const an = j / K * Math.PI * 2, m = add(add([0, 0, 0], x, Math.cos(an)), y, Math.sin(an) * (o.flat ?? 1)); row.push(this.vert(add(q, m, rr), nrm(add(add([0, 0, 0], x, Math.cos(an) * (o.flat ?? 1)), y, Math.sin(an))), (o.bend || 0) * (s / (n - 1)) ** 2, .3)); } rows.push(row); }); const n = rows.length, cl = o.closed; for (let s = 0; s < (cl ? n : n - 1); s++) for (let j = 0; j < K; j++) { const A = rows[s], B = rows[(s + 1) % n], j2 = (j + 1) % K; this.i.push(A[j], B[j], A[j2], A[j2], B[j], B[j2]); } }
}
// ligne de cheveux : front, tempes, nuque
const hl = (front, side, back) => az => { const a = Math.abs(az); return a < 50 ? front - (front - side - 12) * Math.pow(a / 50, 2.4) : a < 100 ? side + 12 - 12 * ((a - 50) / 50) : side + (back - side) * Math.min(1, (a - 100) / 40); };
const L = hl(33, -14, -52);
// mèches de tempes, communes à presque toutes les coupes
const temples = (h, len = -50, w = .021, r = 1.10) => { for (const s of [-1, 1]) h.lock([[s * 58, 34, 1.05], [s * 70, 6, r + .02], [s * 71, (len + 6) / 2, r], [s * 63, len, r - .05]], w, { root: .8 }); };
const S = {
  // vent : tout part d'un côté, comme une voile gonflée ; une mèche décolorée par le sel
  vent(h) {
    h.cap(hl(30, -14, -52), 1.07); h.fan(88, 272, 7, (az, u, i) => [[[az - 6, 62, 1.05], [az + 2, 22, 1.17], [az + 10, -14, 1.20], [az + 24 + (i % 2) * 6, -40 + (i % 2) * 14, 1.46]], .047, { root: .75 }]);
    h.fan(80, 250, 6, (az, u, i) => [[[az - 14, 74, 1.06], [az, 44, 1.24], [az + 14, 22, 1.40], [az + 30, 14 + (i % 2) * 12, 1.76]], .045]);
    for (const [a, e, b, f, c, g, r, w] of [[-92, 40, -50, 74, 62, 62, 1.72, .046], [-70, 52, -10, 78, 74, 46, 1.86, .044], [-100, 62, 180, 84, 104, 42, 1.80, .046], [-60, 34, -22, 60, 48, 52, 1.60, .040]]) h.lock([[a, e, 1.06], [b, f, 1.24], [(b > 90 ? 100 : (b + c) / 2), (f + g) / 2 + 6, 1.38], [c, g, r]], w, { root: .7 });
    temples(h, -48);
    h.lock([[-34, 54, 1.07], [-42, 24, 1.20], [-40, 2, 1.20], [-28, -18, 1.17]], .030); h.lock([[-26, 58, 1.08], [-14, 34, 1.23], [2, 14, 1.24], [20, -4, 1.22]], .037); h.lock([[-8, 62, 1.09], [12, 42, 1.27], [34, 22, 1.30], [54, 4, 1.32]], .037);
    h.lock([[14, 64, 1.08], [40, 44, 1.28], [62, 28, 1.40], [80, 20, 1.66]], .037); h.cur = 10; h.lock([[-16, 64, 1.13], [2, 44, 1.31], [20, 26, 1.34], [38, 8, 1.36]], .020, { root: .5 }); h.cur = 8;
  },
  // pics : couronne de grandes pointes franches
  pics(h) {
    h.cap(hl(32, -14, -52), 1.09);
    h.fan(98, 262, 5, (az, u, i) => [[[az, 0, 1.05], [az, -22, 1.17], [az, -44, 1.24 + (i % 2) * .06]], .046, { root: .9, p: 1.9 }]);
    for (let i = 0; i < 6; i++) { const az = 78 + i * 40.8, s = az > 180 ? -1 : 1; h.spike(az, 6, [az + s * 6, -10 + (i % 2) * 8, 1.66], .050); }
    for (let i = 0; i < 7; i++) { const az = 62 + i * 39.3, s = az > 180 ? -1 : 1; h.spike(az, 34, [az + s * 8, 30 + (i % 2) * 6, 1.86 + (i % 2) * .1], .056); }
    for (let i = 0; i < 5; i++) { const az = 40 + i * 60; h.spike(az, 62, [az + (az > 180 ? -10 : 10), 60, 2.0], .058); } h.spike(150, 84, [170, 78, 2.06], .060); h.spike(-20, 70, [-34, 72, 1.98], .056); h.spike(18, 66, [34, 66, 1.96], .054);
    temples(h, -42, .022, 1.12);
    for (const [a, b, e, r, w] of [[-44, -58, 8, 1.36, .032], [-22, -30, 6, 1.33, .036], [2, 6, 0, 1.33, .038], [26, 36, 8, 1.35, .036], [46, 62, 12, 1.38, .032]]) h.lock([[a * .8, 56, 1.07], [a, 40, 1.27], [(a + b) / 2, 22, 1.33], [b, e, r]], w, { root: .8, p: 1.7, th: .5 });
  },
  // flamme : une seule houppe qui monte et se couche en arrière
  flamme(h) {
    h.cap(hl(36, -8, -46), 1.04); h.fan(92, 268, 7, (az, u, i) => [[[az, 40, 1.05], [az, 8, 1.12], [az, -20, 1.12], [az, -46, 1.16]], .042, { root: .9 }]); temples(h, -38, .022);
    for (const [x, z, H, w, l, b] of [[-.066, .050, .120, .046, -.034, .03], [.064, .046, .130, .048, .044, .03], [-.038, .072, .150, .050, -.016, .06], [.034, .074, .168, .052, .034, .07], [-.074, -.02, .150, .050, -.052, .09], [.076, -.03, .155, .050, .062, .09], [.000, .030, .205, .060, .024, .12], [-.03, -.06, .180, .058, -.024, .14], [.04, -.07, .175, .058, .036, .14], [0, -.10, .135, .056, 0, .15]]) { const y0 = 1.490 + .1335 * Math.sqrt(Math.max(.02, 1 - (x / .1105) ** 2 - ((z + .017) / .1165) ** 2)); h.lock([{ x: [x, y0 - .012, z] }, { x: [x * 1.12, y0 + H * .34, z + .018] }, { x: [x * .9 + l * .3, y0 + H * .72, z - b * .10] }, { x: [x * .7 + l, y0 + H, z - b] }], w, { free: 1, up: [x * 4, .25, z * 3 + .35], root: 1, p: 1.6, th: .55, wrap: 0 }); }
    for (const [a, b, e, r, w] of [[-44, -52, 4, 1.18, .026], [-22, -30, 10, 1.24, .028], [6, 0, 4, 1.26, .030], [32, 42, 8, 1.24, .029]]) h.lock([[a, 50, 1.05], [(a + b) / 2, 30, 1.21], [b, e, r]], w, { p: 1.8 });
  },
  // carré court, frange pleine
  carre(h) {
    h.cap(L); h.fan(66, 294, 11, (az, u, i) => [[[az, 76, 1.05], [az, 34, 1.17], [az, -20, 1.20], [az - Math.sign(180 - az) * 5, -76, 1.16, 0, -.008]], .044, { root: .5, p: 5 }]);
    for (const [a, b, e, w] of [[-46, -50, -14, .030], [-28, -30, -6, .032], [-9, -10, -3, .032], [10, 9, -4, .032], [29, 30, -7, .032], [47, 51, -15, .030]]) h.lock([[a * .6, 74, 1.06], [a, 38, 1.18], [b, e, 1.18]], w, { root: .5, p: 4.5 });
    for (const s of [-1, 1]) h.lock([[s * 52, 50, 1.08], [s * 66, 10, 1.19], [s * 66, -36, 1.17], [s * 54, -84, 1.12, 0, -.012]], .029, { root: .7, p: 3.4 });
  },
  // longue tresse sur l'épaule
  tresse(h) {
    h.cap(hl(35, -12, -50)); h.fan(74, 286, 9, (az, u) => [[[az, 74, 1.05], [az, 34, 1.15], [az + (180 - az) * .16, -6, 1.15], [az + (150 - az) * .62, -44, 1.10]], .042, { root: .5, p: 6 }]);
    h.lock([[-4, 70, 1.07], [-26, 42, 1.20], [-46, 12, 1.21], [-56, -22, 1.17]], .040); h.lock([[2, 70, 1.07], [22, 44, 1.21], [42, 16, 1.23], [58, -14, 1.24]], .040); for (const s of [-1, 1]) h.lock([[s * 54, 36, 1.08], [s * 68, 0, 1.17], [s * 68, -44, 1.14], [s * 58, -92, 1.10, 0, -.03]], .021, { root: .7 });
    const base = [.045, 1.395, -.100], N = 8; for (let i = 0; i < N; i++) { const f = i / N, k = i % 2 ? 1 : -1, x = base[0] + .055 * Math.sin(f * 1.5), y = base[1] - .045 * i, z = base[2] + .02 * f + .10 * f * f, s = .034 * (1 - f * .35); h.lock([{ x: [x + k * s * .9, y + .022, z] }, { x: [x + k * s * .5, y - .012, z - .010] }, { x: [x - k * s * .55, y - .044, z] }], s, { free: 1, up: [.15, .1, -1], root: .7, p: 3, th: .7, wrap: 0, bend: 0, seg: 6 }); h.lock([{ x: [x + k * s * .9, y + .022, z + .012] }, { x: [x + k * s * .5, y - .012, z + .022] }, { x: [x - k * s * .55, y - .044, z + .012] }], s, { free: 1, up: [.3, .1, 1], root: .7, p: 3, th: .7, wrap: 0, bend: 0, seg: 6 }); }
    const f = 1, tx = base[0] + .055 * Math.sin(1.5), ty = base[1] - .045 * N; h.cur = 9; h.ball([tx, ty + .008, base[2] + .125], .017); h.cur = 8; for (const k of [-1, 1]) h.lock([{ x: [tx, ty, base[2] + .125] }, { x: [tx + k * .012, ty - .04, base[2] + .13] }, { x: [tx + k * .006, ty - .085, base[2] + .135] }], .020, { free: 1, up: [0, 0, 1], wrap: 0, th: .6, bend: 0 });
  },
  // queue de cheval haute, mèches libres devant
  queue(h) {
    h.cap(hl(35, -12, -50)); h.fan(60, 300, 11, (az, u) => [[[az, -30 + 26 * Math.abs(Math.cos(az * D2R)), 1.04], [az + (180 - az) * .10, 10, 1.12], [az + (180 - az) * .34, 38, 1.14], [180, 56, 1.12]], .042, { root: .7, p: 7 }]);
    h.lock([[-6, 66, 1.07], [-28, 40, 1.21], [-44, 12, 1.23], [-48, -18, 1.20]], .034); h.lock([[-2, 66, 1.09], [-8, 38, 1.24], [-14, 14, 1.25], [-24, -6, 1.22]], .028); h.lock([[4, 66, 1.08], [24, 44, 1.23], [44, 20, 1.27], [62, 0, 1.32]], .036); for (const s of [-1, 1]) h.lock([[s * 56, 30, 1.07], [s * 68, 0, 1.15], [s * 66, -40, 1.13], [s * 56, -78, 1.10]], .018, { root: .7 });
    const b = onHead(180, 52, 1.22); h.cur = 9; h.ball(b, [.027, .024, .022]); h.cur = 8; for (const [x, w, l, o, y] of [[0, .056, .33, .13, .055], [-.055, .044, .29, .11, .05], [.055, .044, .30, .11, .05], [-.03, .042, .36, .07, .03], [.035, .042, .35, .06, .03], [0, .046, .38, .03, .01]]) h.lock([{ x: b }, { x: [b[0] + x * .8, b[1] + y, b[2] - .05 - o * .35] }, { x: [b[0] + x * 1.25, b[1] - .10, b[2] - .07 - o * .8] }, { x: [b[0] + x * 1.0, b[1] - l * .72, b[2] - .05 - o * .7] }, { x: [b[0] + x * 1.7, b[1] - l, b[2] - .07 - o] }], w, { free: 1, up: [x * 6, .35, -1], root: .35, p: 2.4, th: .42, wrap: 0, seg: 13 });
  },
  // deux couettes hautes
  couettes(h) {
    h.cap(hl(35, -12, -50)); for (const s of [-1, 1]) h.fan(0, 5, 6, (_, u, i) => { const a = 20 + i * 31; return [[[s * a * .55, 72, 1.05], [s * (a * .8 + 16), 46, 1.13], [s * (a * .5 + 50), 26 - (i > 3 ? 10 : 0), 1.13], [s * 96, 22, 1.14]], .040, { root: .8, p: 7 }]; }); h.fan(110, 250, 5, (az) => [[[az, -46, 1.04], [az, -18, 1.10], [az + (az < 180 ? -1 : 1) * 14, 8, 1.12], [az < 180 ? 98 : 262, 22, 1.12]], .040, { root: .8, p: 6 }]);
    for (const [a, b, e, w] of [[-38, -44, -8, .030], [-20, -22, 0, .032], [0, 3, -6, .033], [20, 24, 1, .032], [38, 45, -7, .030]]) h.lock([[a * .4, 68, 1.07], [a, 38, 1.20], [b, e, 1.19]], w, { root: .5, p: 3 }); for (const s of [-1, 1]) h.lock([[s * 54, 34, 1.08], [s * 67, 2, 1.16], [s * 67, -34, 1.14], [s * 57, -70, 1.10]], .018, { root: .7 });
    for (const s of [1, -1]) { const b = onHead(100 * s, 24, 1.20); h.cur = 9; h.ball(b, [.018, .024, .024]); h.cur = 8; for (const [z, y, l, w, k] of [[.0, .045, .20, .042, 1], [.045, .02, .22, .036, .8], [-.05, .02, .21, .038, .85], [.01, -.02, .25, .036, .55]]) h.lock([{ x: b }, { x: [b[0] + s * .055, b[1] + y, b[2] + z * .6] }, { x: [b[0] + s * .098 * k, b[1] - .055, b[2] + z * 1.1] }, { x: [b[0] + s * (.085 * k + .02), b[1] - l, b[2] + z * .9 - .01] }], w, { free: 1, up: [s, .5, z * 8], root: .35, p: 2.2, th: .5, wrap: 0 }); }
  },
  // crête
  crete(h) {
    h.cap(hl(35, -10, -48), 1.022, { t: 0 }); const n = 9; for (let i = 0; i < n; i++) { const t = i / (n - 1), el = 34 + t * 128, back = el > 90, az = back ? 180 : 0, e = back ? 180 - el : el, H = .17 + .075 * Math.sin(t * 3 + .15), a = el * D2R, b = onHead(az, e, 1.0), d = nrm([0, Math.sin(a) + .10, Math.cos(a) - .22]); h.lock([{ x: b }, { x: [(i % 2 ? .008 : -.008), b[1] + d[1] * H * .5, b[2] + d[2] * H * .5 + .012] }, { x: [(i % 2 ? .026 : -.018), b[1] + d[1] * H, b[2] + d[2] * H - .022] }], .046, { free: 1, up: [1, 0, 0], root: 1, p: 1.5, th: .62, wrap: 0 }); }
    for (const [a, b] of [[-10, -20], [10, 16]]) h.lock([[a, 42, 1.04], [(a + b) / 2, 26, 1.19], [b, 8, 1.20]], .024, { p: 1.7 });
  },
  // afro : nuage de boules
  afro(h) { h.cap(L, 1.10); const B = [], n = h.lod ? 22 : 38; for (let i = 0; i < n; i++) { const y = 1 - (i + .5) / n * 1.62, a = i * 2.39996, q = Math.sqrt(Math.max(0, 1 - y * y)), d = [Math.cos(a) * q, y, Math.sin(a) * q]; if (d[2] > .50 && y < .30) continue; if (y < -.10 && d[2] > -.05) continue; B.push([[C[0] + d[0] * .142, C[1] + .030 + d[1] * .142, C[2] - .014 + d[2] * .138], (h.lod ? .066 : .056) + (i * 7 % 5) * .003]); } for (const x of [-.06, -.02, .025, .065]) B.push([[x, 1.572 - Math.abs(x) * .25, .098 - Math.abs(x) * .35], .034]); h.cloud(B); },
  // locks : épais cordons ramenés en arrière
  locks(h) {
    h.cap(hl(36, -10, -46)); const rope = t => t < .9 ? .92 + .08 * Math.sin(t * 34) : Math.sqrt(Math.max(0, 1 - ((t - .9) / .1) ** 2)); const o = { th: .95, prof: rope, wrap: 0, seg: 15, root: 1 };
    h.fan(-58, 58, 8, (az, u, i) => [[[az, 36, 1.05], [az * 1.1, 62, 1.18], [az < 0 ? -150 : 150, 66, 1.22], [az < 0 ? -168 + i * 3 : 168 - (7 - i) * 3, 22, 1.30], [az < 0 ? -160 : 160, -30, 1.40, 0, -.04]], .0165, o]); h.fan(70, 290, 12, (az, u, i) => [[[az, 26 + (i % 2) * 20, 1.05], [az, 14, 1.22], [az, -30, 1.30 + (i % 2) * .08], [az, -70, 1.36 + (i % 2) * .1, 0, -.06 - (i % 3) * .02]], .0170, o]);
    for (const [a, b, e] of [[-34, -48, -34], [30, 50, -22], [-18, -30, -4]]) h.lock([[a, 40, 1.07], [a, 30, 1.26], [b, 4, 1.26], [b, e, 1.24]], .0150, o);
  },
  // rasé
  rase(h) { h.cap(hl(35, -8, -46), 1.018, { t: .05 }); },
  // casque lisse, longue mèche sur l'œil
  meche(h) {
    h.cap(hl(22, -18, -52), 1.05); h.fan(78, 282, 9, (az, u, i) => [[[az, 76, 1.05], [az, 36, 1.17], [az, -14, 1.19], [az + (i % 2 ? 7 : -7), -58, 1.26]], .045, { root: .5, p: 2.8 }]);
    h.lock([[26, 66, 1.08], [-4, 48, 1.24], [-26, 16, 1.25], [-34, -36, 1.18]], .050, { root: .5 }); h.lock([[24, 68, 1.10], [8, 44, 1.27], [-6, 18, 1.27], [-12, -14, 1.22]], .036, { root: .5 }); h.lock([[28, 66, 1.08], [40, 40, 1.22], [52, 12, 1.24], [58, -18, 1.22]], .036, { root: .5 });
    h.lock([[-54, 44, 1.08], [-66, 6, 1.18], [-66, -36, 1.16], [-54, -82, 1.10]], .028, { root: .7 }); h.lock([[54, 40, 1.08], [68, 4, 1.18], [67, -36, 1.16], [56, -76, 1.10]], .026, { root: .7 }); h.lock([{ x: [.01, 1.612, -.05] }, { x: [.03, 1.665, -.05] }, { x: [.075, 1.672, -.045] }], .013, { free: 1, up: [0, .3, 1], wrap: 0, th: .6 });
  },
  // boucles : grosses virgules qui se retournent
  boucles(h) {
    h.cap(L, 1.08); const wave = (az, el, len, w, k = 1, r = 1.30) => h.lock([[az, el, 1.06], [az + 7 * k, el - len * .22, r * .96], [az - 5 * k, el - len * .50, r * 1.02], [az + 8 * k, el - len * .76, r], [az + 20 * k, el - len * .92, r * 1.10], [az + 17 * k, el - len * .72, r * 1.20]], w, { root: .8, p: 2.6, th: .62, wrap: .5, seg: 16 });
    h.fan(72, 288, 9, (az, u, i) => { wave(az, 44, 92 - (i % 2) * 12, .038, i % 2 ? 1 : -1, 1.27); return [[[az, 60, 1.05], [az, 30, 1.16], [az, 0, 1.18]], .04]; }); h.fan(60, 300, 8, (az, u, i) => { wave(az, 74, 62, .044, i % 2 ? -1 : 1, 1.40); return [[[az, 70, 1.1], [az, 50, 1.3], [az, 34, 1.36]], .045]; });
    for (const [a, l, w, k, r] of [[-48, 74, .030, -1, 1.27], [-26, 58, .034, 1, 1.32], [2, 54, .036, -1, 1.35], [28, 58, .034, 1, 1.32], [48, 72, .029, 1, 1.27]]) wave(a, 58, l, w, k, r); temples(h, -50, .020, 1.13);
  },
  // chignon, raie au milieu
  chignon(h) {
    h.cap(hl(36, -12, -50)); h.fan(50, 310, 12, (az) => [[[az, -34 + 34 * Math.abs(Math.cos(az * D2R)), 1.04], [az + (180 - az) * .08, 14, 1.12], [az + (180 - az) * .30, 46, 1.14], [180, 72, 1.14]], .040, { root: .7, p: 7 }]);
    for (const s of [-1, 1]) { h.lock([[s * 2, 62, 1.08], [s * 24, 42, 1.21], [s * 46, 8, 1.22], [s * 54, -34, 1.18]], .036); h.lock([[s * 50, 34, 1.07], [s * 66, 2, 1.17], [s * 66, -40, 1.15], [s * 54, -84, 1.09]], .017, { root: .7 }); }
    const b = [0, 1.672, -.062]; h.cloud([[b, .052], [[-.030, 1.690, -.050], .036], [[.030, 1.684, -.075], .037], [[0, 1.700, -.080], .036]], 16); h.cur = 9; h.tube(Array.from({ length: 14 }, (_, i) => { const a = i / 14 * 6.283; return [b[0] + Math.cos(a) * .043, b[1] - .030 + Math.sin(a) * .010, b[2] + .004 + Math.sin(a) * .043]; }), .010, { closed: 1 }); h.cur = 8; h.lock([[180, 40, 1.10], [176, 10, 1.22], [186, -20, 1.24], [170, -46, 1.34]], .014); 
  },
  // long et lisse, jusqu'aux omoplates
  long(h) {
    h.cap(hl(34, -14, -52)); h.fan(72, 288, 10, (az, u, i) => { const c = Math.cos(az * D2R), s = Math.sin(az * D2R); return [[[az, 76, 1.05], [az, 34, 1.17], [az, -30, 1.20], [az, -80, 1.22, s * .010, -.05, c * .01], [az, -80, 1.30, s * .020, -.22 - (i % 3) * .025, c * .02 - .01]], .047, { root: .5, p: 3.2, seg: 14 }]; });
    h.lock([[-6, 72, 1.07], [-26, 44, 1.21], [-44, 12, 1.22], [-50, -26, 1.18]], .038); h.lock([[0, 72, 1.09], [-4, 42, 1.24], [-10, 14, 1.24], [-20, -10, 1.20]], .030); h.lock([[6, 72, 1.08], [26, 46, 1.22], [46, 16, 1.23], [56, -20, 1.20]], .038); for (const s of [-1, 1]) h.lock([[s * 52, 46, 1.08], [s * 66, 6, 1.19], [s * 67, -44, 1.18], [s * 60, -84, 1.18, 0, -.05], [s * 52, -84, 1.16, 0, -.15]], .027, { root: .7, seg: 14 });
  },
  // rivale : cheveux blancs en lames, asymétriques
  lames(h) {
    h.cap(hl(34, -14, -52)); h.fan(80, 280, 8, (az, u, i) => { const s = Math.sin(az * D2R), c = Math.cos(az * D2R); return [[[az, 74, 1.05], [az, 34, 1.18], [az, -16, 1.24], [az, -60, 1.42 + (i % 2) * .16, s * .02, -.02 - (i % 2) * .05, c * .03]], .050, { root: .5, p: 1.8 }]; }); h.fan(100, 260, 5, (az, u, i) => { const s = Math.sin(az * D2R), c = Math.cos(az * D2R); return [[[az, 60, 1.08], [az, 24, 1.28], [az, -8, 1.50], [az, -24, 1.96, s * .02, 0, c * .03]], .042, { root: .6, p: 1.7 }]; });
    h.lock([[18, 70, 1.08], [-12, 50, 1.25], [-34, 14, 1.26], [-44, -52, 1.20]], .044, { root: .5, p: 1.8 }); h.lock([[16, 72, 1.11], [2, 46, 1.29], [-8, 18, 1.28], [-14, -26, 1.20]], .026, { root: .5, p: 1.7 }); h.lock([[22, 68, 1.08], [38, 44, 1.24], [52, 14, 1.27], [60, -30, 1.26]], .036, { root: .5, p: 1.8 }); h.lock([[-52, 42, 1.08], [-66, 0, 1.21], [-66, -50, 1.20], [-56, -92, 1.16, 0, -.07]], .030, { p: 1.8 }); h.lock([[54, 38, 1.08], [68, 0, 1.20], [68, -44, 1.18], [60, -88, 1.16, 0, -.04]], .026, { p: 1.8 });
  },
  // bol
  bol(h) {
    h.cap(L); h.fan(62, 298, 12, (az, u, i) => [[[az, 78, 1.05], [az, 40, 1.19], [az, -4, 1.23], [az, -38 + 3 * (i % 2), 1.17]], .042, { root: .45, p: 5.5 }]); for (const [a, e, w] of [[-52, -14, .034], [-32, -9, .035], [-11, -7, .035], [11, -7, .035], [32, -9, .035], [52, -14, .034]]) h.lock([[a * .5, 78, 1.06], [a, 40, 1.21], [a, e, 1.18]], w, { root: .45, p: 6 }); h.lock([{ x: [0, 1.618, -.04] }, { x: [-.012, 1.665, -.045] }, { x: [-.045, 1.680, -.05] }], .012, { free: 1, up: [0, .3, 1], wrap: 0, th: .6 });
  },
  // banane rockabilly
  banane(h) {
    h.cap(hl(36, -12, -48)); h.fan(74, 286, 9, (az) => [[[az - Math.sign(180 - az) * 22, 30, 1.05], [az, 14, 1.14], [az + Math.sign(180 - az) * 12, -10, 1.15], [180 + (az - 180) * .55, -36, 1.17]], .038, { root: .7, p: 3 }]); temples(h, -56, .024, 1.09);
    for (const [x, w] of [[-.062, .036], [-.024, .042], [.018, .042], [.058, .036]]) h.lock([{ x: [x * .9, 1.560, .078 - Math.abs(x) * .25] }, { x: [x, 1.628, .150 - Math.abs(x) * .5] }, { x: [x * 1.05, 1.712, .120 - Math.abs(x) * .5] }, { x: [x, 1.704, .030] }, { x: [x * .9, 1.640, -.055] }, { x: [x * .8, 1.590, -.110] }], w, { free: 1, up: [x * 3, .4, 1], root: .85, p: 4, th: .55, wrap: 0, seg: 16 }); h.lock([[14, 40, 1.06], [22, 26, 1.24], [14, 6, 1.24], [2, 2, 1.20]], .015);
  },
  // court et ébouriffé
  court(h) {
    h.cap(L, 1.05); h.fan(84, 276, 8, (az, u, i) => [[[az, 34, 1.05], [az, 6, 1.15], [az + 8, -20, 1.18], [az + 14, -40 + (i % 2) * 8, 1.28]], .042, { root: .8 }]); h.fan(70, 290, 8, (az, u, i) => [[[az, 66, 1.06], [az + 6, 44, 1.20], [az + 16, 26, 1.28], [az + 24, 16 + (i % 2) * 10, 1.46]], .044]); for (const [a, b, c, r] of [[-60, 10, 56, 1.44], [-120, 100, 62, 1.46], [140, 60, 60, 1.46]]) h.lock([[a, 70, 1.07], [a + 20, 84, 1.22], [b, c, r]], .044); temples(h, -44, .020);
    for (const [a, b, e, r, w] of [[-34, -46, 4, 1.22, .030], [-16, -20, 2, 1.25, .032], [4, 12, 0, 1.26, .033], [24, 34, 6, 1.26, .032], [42, 56, 12, 1.28, .028]]) h.lock([[a * .7 - 6, 60, 1.07], [a, 34, 1.22], [b, e, r]], w, { root: .6, p: 1.9 });
  },
  // couronne grise et front dégagé (anciens)
  ancien(h) { h.cap(az => Math.abs(az) < 70 ? 90 : 26 - 74 * Math.min(1, (Math.abs(az) - 70) / 60), 1.03); h.fan(74, 286, 11, (az, u, i) => [[[az, 26, 1.03], [az, 2, 1.16], [az + (i % 2 ? 6 : -6), -28, 1.20], [az, -46, 1.26]], .034, { root: .8 }]); },
  chauve() { },
};
export const HAIRS = Object.keys(S);
// racines peintes sur le crâne : [front, tempes, nuque, force]
export const SCALP = { chauve: [0, 0, 0, 0], ancien: [0, 0, 0, 0], crete: [35, -8, -44, .42], rase: [35, -8, -46, .72], flamme: [34, -8, -46, 1], afro: [34, -12, -50, 1], meche: [26, -18, -52, 1] };
const TIGHT = { crete: 1.075, rase: 1.075, chauve: 1.06, ancien: 1.10, queue: 1.17, chignon: 1.17 };
// ---------- accessoires (partie 9 = couleur A, 10 = couleur B, 11 = noir/verre)
const ring = (n, f) => Array.from({ length: n }, (_, i) => f(i / n * Math.PI * 2, i / n)), dA = a => { let d = a / D2R; return d > 180 ? 360 - d : d; };
const ACC = {
  bandeau(h) { h.cur = 9; h.tube(ring(30, a => onHead(a / D2R, 25 - 20 * Math.min(1, dA(a) / 150), h.tight || 1.20)), .016, { closed: 1, flat: 1 }); for (const s of [.05, -.045]) h.lock([{ x: [0, 1.500, -.158] }, { x: [s, 1.470, -.200] }, { x: [s * 1.6, 1.370, -.225] }], .020, { free: 1, up: [0, .3, -1], wrap: 0, th: .25, p: 6 }); },
  lunettes(h) { h.cur = 11; for (const s of [1, -1]) { h.tube(ring(20, a => { const x = Math.cos(a), y = Math.sin(a); return [s * .0465 + Math.sign(x) * Math.pow(Math.abs(x), .8) * .0345, 1.427 + Math.sign(y) * Math.pow(Math.abs(y), .8) * .0275, .1015 - .010 * Math.max(0, x * s)]; }), .0030, { closed: 1 }); h.tube([[s * .080, 1.434, .090], [s * .102, 1.438, .040], [s * .108, 1.434, -.015]], .0030); } h.tube([[-.0125, 1.431, .1035], [0, 1.436, .107], [.0125, 1.431, .1035]], .0030); },
  lunettes_mer(h) { h.cur = 9; h.tube(ring(28, a => onHead(a / D2R, 44 - 30 * Math.min(1, dA(a) / 150), 1.23)), .011, { closed: 1 }); h.cur = 10; for (const s of [1, -1]) h.ball(onHead(s * 23, 44, 1.32), [.040, .029, .024], 14); h.cur = 11; for (const s of [1, -1]) h.ball(onHead(s * 23, 44.5, 1.43), [.031, .021, .016], 14); },
  // chapeau de paille : calotte basse, large bord qui ondule
  paille(h) { h.cur = 9; h.cap(() => 27, 1.20); const n = h.lod ? 16 : 28, top = [], bot = []; for (let i = 0; i <= n; i++) { const az = i / n * 360, a = onHead(az, 26, 1.19), w = .088 + .008 * Math.sin(az * D2R * 3), c = Math.cos(az * D2R), s = Math.sin(az * D2R), y = a[1] - .012 + .010 * Math.cos(az * D2R * 2) - .010 * c; top.push([h.vert(a, [0, 1, 0]), h.vert([a[0] + s * w, y, a[2] + c * w], [s * .2, 1, c * .2])]); bot.push([h.vert([a[0], a[1] - .008, a[2]], [0, -1, 0], 0, .3, 0, 1), h.vert([a[0] + s * w, y - .008, a[2] + c * w], [0, -1, 0], 0, .3, 0, 1)]); } for (let i = 0; i < n; i++) { h.i.push(top[i][0], top[i][1], top[i + 1][0], top[i][1], top[i + 1][1], top[i + 1][0]); h.i.push(bot[i][0], bot[i + 1][0], bot[i][1], bot[i][1], bot[i + 1][0], bot[i + 1][1]); h.i.push(top[i][1], bot[i][1], top[i + 1][1], bot[i][1], bot[i + 1][1], top[i + 1][1]); } h.cur = 10; h.tube(ring(28, a => onHead(a / D2R, 30, 1.215)), .013, { closed: 1 }); },
  casquette(h) { h.cur = 9; h.cap(az => 26 - 16 * Math.min(1, Math.abs(az) / 90), 1.17); const n = h.lod ? 8 : 14, top = [], bot = []; for (let i = 0; i <= n; i++) { const az = -54 + 108 * i / n, a = onHead(az, 24, 1.165), k = Math.cos(az / 54 * 1.35); top.push([h.vert(a, [0, 1, .2]), h.vert([a[0] * 1.02, a[1] - .020 * k, a[2] + .092 * k], [0, 1, .3])]); bot.push([h.vert([a[0], a[1] - .007, a[2]], [0, -1, 0], 0, .3, 0, 1), h.vert([a[0] * 1.02, a[1] - .027 * k, a[2] + .092 * k], [0, -1, 0], 0, .3, 0, 1)]); } for (let i = 0; i < n; i++) { h.i.push(top[i][0], top[i][1], top[i + 1][0], top[i][1], top[i + 1][1], top[i + 1][0]); h.i.push(bot[i][0], bot[i + 1][0], bot[i][1], bot[i][1], bot[i + 1][0], bot[i + 1][1]); h.i.push(top[i][1], bot[i][1], top[i + 1][1], bot[i][1], bot[i + 1][1], top[i + 1][1]); } h.cur = 10; h.ball(onHead(0, 90, 1.18), .011, 8); },
  bonnet(h) { h.cur = 9; h.cap(az => 24 - 24 * Math.min(1, Math.abs(az) / 100), 1.17, { bump: .008 }); h.cur = 10; h.tube(ring(28, a => onHead(a / D2R, 26 - 24 * Math.min(1, dA(a) / 100), 1.18)), .021, { closed: 1 }); h.ball(onHead(180, 84, 1.32), .034, 14); },
  bandana(h) { h.cur = 9; h.cap(az => 24 - 34 * Math.min(1, Math.abs(az) / 120), 1.15); h.cur = 10; h.tube(ring(26, a => onHead(a / D2R, 25 - 34 * Math.min(1, dA(a) / 120), 1.16)), .010, { closed: 1 }); for (const s of [.05, -.04]) h.lock([{ x: [0, 1.465, -.150] }, { x: [s, 1.44, -.19] }, { x: [s * 1.5, 1.34, -.21] }], .022, { free: 1, up: [0, .3, -1], wrap: 0, th: .25, p: 4 }); },
  marin(h) { h.cur = 9; h.cap(az => 30 - 10 * Math.min(1, Math.abs(az) / 90), 1.22); h.tube(ring(28, a => { const q = onHead(a / D2R, 46, 1.40); return [q[0], q[1] + .012 * Math.cos(a), q[2]]; }), .028, { closed: 1 }); h.cur = 10; h.tube(ring(28, a => onHead(a / D2R, 27 - 6 * Math.min(1, dA(a) / 90), 1.17)), .016, { closed: 1 }); h.cur = 11; const n = 12, T = []; for (let i = 0; i <= n; i++) { const az = -46 + 92 * i / n, a = onHead(az, 22, 1.16), k = Math.cos(az / 46 * 1.4); T.push([h.vert(a, [0, .8, .5]), h.vert([a[0] * 1.02, a[1] - .032 * k, a[2] + .058 * k], [0, .8, .6])]); } for (let i = 0; i < n; i++) { h.i.push(T[i][0], T[i][1], T[i + 1][0], T[i][1], T[i + 1][1], T[i + 1][0]); } },
  echarpe(h) { h.bone = 2; h.cur = 9; h.tube(ring(24, a => [Math.sin(a) * .066, 1.284 + .012 * Math.cos(a) + .005 * Math.sin(a * 3), -.012 + Math.cos(a) * .066]), .027, { closed: 1 }); for (const [x, l] of [[.045, .36], [.012, .30]]) h.lock([{ x: [x, 1.285, -.080] }, { x: [x * 1.6, 1.25, -.125] }, { x: [x * 2, 1.25 - l * .5, -.150] }, { x: [x * 2.2, 1.25 - l, -.165] }], .032, { free: 1, up: [0, .2, -1], wrap: 0, th: .22, p: 12, root: .8, bend: 1.6 }); h.bone = 4; },
  sifflet(h) { h.bone = 2; h.cur = 10; h.tube(ring(20, a => [Math.sin(a) * .054, 1.262 - .060 * (Math.cos(a) * .5 + .5), .000 + Math.cos(a) * .082]), .0028, { closed: 1 }); h.cur = 9; h.ball([0, 1.192, .092], [.013, .012, .018], 10); h.bone = 4; },
  barbe(h) { h.cur = 8; for (let i = 0; i < 11; i++) { const az = -80 + i * 16, a = az * D2R, c = Math.cos(a), s = Math.sin(a); h.lock([{ x: [s * .090, 1.402 - .034 * c, .006 + c * .080] }, { x: [s * .094, 1.360 - .034 * c, .014 + c * .096] }, { x: [s * .066, 1.330 - .060 * c, .016 + c * .092] }], .026, { free: 1, up: [s, 0, c], th: .5, root: .8, p: 2, wrap: 0, bend: .2 }); } for (const s of [1, -1]) h.lock([{ x: [s * .002, 1.381, .098] }, { x: [s * .026, 1.380, .097] }, { x: [s * .052, 1.366, .080] }], .012, { free: 1, up: [0, .2, 1], th: .7, wrap: 0, bend: 0 }); },
  moustache(h) { h.cur = 8; for (const s of [1, -1]) h.lock([{ x: [s * .001, 1.381, .098] }, { x: [s * .028, 1.381, .097] }, { x: [s * .056, 1.374, .080] }], .0125, { free: 1, up: [0, .2, 1], th: .7, wrap: 0, bend: 0 }); },
  pansement() { },
};
export function buildHair(style, acc, seed, lod) {
  const h = new HairB(lod), r = rng(seed); h.tight = TIGHT[style]; for (const a of acc || []) if (['casquette', 'bonnet', 'marin', 'bandana', 'paille'].includes(a)) h.hat = 22; (S[style] || S.court)(h, r); for (const a of acc || []) ACC[a]?.(h, r);
  const I = h.i, P = h.p, N = h.n; for (let k = 0; k < I.length; k += 3) { const a = I[k] * 3, b = I[k + 1] * 3, c = I[k + 2] * 3, n = cross([P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]], [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]]); if (n[0] * (N[a] + N[b] + N[c]) + n[1] * (N[a + 1] + N[b + 1] + N[c + 1]) + n[2] * (N[a + 2] + N[b + 2] + N[c + 2]) < 0) { const t = I[k + 1]; I[k + 1] = I[k + 2]; I[k + 2] = t; } } return h;
}
