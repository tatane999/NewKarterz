// Petit sculpteur SDF : fusionne des primitives en volumes organiques, les maille (surface nets),
// calcule normales exactes, occlusion ambiante, couleurs et poids de squelette.
const D2R = Math.PI / 180;
export const hex = h => [(h >> 16) & 255, (h >> 8) & 255, h & 255].map(v => v / 255);

function rotM(r) { // Euler XYZ (degrés) -> matrice 3x3 (monde = R * local)
  const [a, b, c] = r.map(v => v * D2R);
  const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
  return [cb * cc, -cb * sc, sb, ca * sc + sa * sb * cc, ca * cc - sa * sb * sc, -sa * cb, sa * sc - ca * sb * cc, sa * cc + ca * sb * sc, ca * cb];
}
const len = Math.hypot;
const mk = (d, box, o) => ({ d, box, ...(o || {}) });
function local(cx, cy, cz, o, f) {
  if (!o || !o.rot) return (x, y, z) => f(x - cx, y - cy, z - cz);
  const m = rotM(o.rot);
  return (x, y, z) => { x -= cx; y -= cy; z -= cz; return f(m[0] * x + m[3] * y + m[6] * z, m[1] * x + m[4] * y + m[7] * z, m[2] * x + m[5] * y + m[8] * z); };
}
export const S = (x, y, z, r, o) => mk((a, b, c) => len(a - x, b - y, c - z) - r, [x - r, y - r, z - r, x + r, y + r, z + r], { ...o, args: ['S', x, y, z, r] });
export const E = (x, y, z, rx, ry, rz, o) => {
  const R = Math.max(rx, ry, rz);
  return mk(local(x, y, z, o, (a, b, c) => {
    const k0 = len(a / rx, b / ry, c / rz), k1 = len(a / (rx * rx), b / (ry * ry), c / (rz * rz));
    return k1 < 1e-9 ? -Math.min(rx, ry, rz) : k0 * (k0 - 1) / k1;
  }), [x - R, y - R, z - R, x + R, y + R, z + R], { ...o, args: ['E', x, y, z, rx, ry, rz] });
};
export const C = (ax, ay, az, bx, by, bz, r1, r2, o) => { // capsule conique
  if (r2 === undefined) r2 = r1;
  const vx = bx - ax, vy = by - ay, vz = bz - az, L2 = vx * vx + vy * vy + vz * vz || 1e-9;
  return mk((x, y, z) => {
    let t = ((x - ax) * vx + (y - ay) * vy + (z - az) * vz) / L2; t = t < 0 ? 0 : t > 1 ? 1 : t;
    return len(x - ax - vx * t, y - ay - vy * t, z - az - vz * t) - (r1 + (r2 - r1) * t);
  }, [Math.min(ax - r1, bx - r2), Math.min(ay - r1, by - r2), Math.min(az - r1, bz - r2), Math.max(ax + r1, bx + r2), Math.max(ay + r1, by + r2), Math.max(az + r1, bz + r2)], { ...o, args: ['C', ax, ay, az, bx, by, bz, r1, r2] });
};
export const B = (x, y, z, sx, sy, sz, r, o) => {
  const R = len(sx, sy, sz);
  return mk(local(x, y, z, o, (a, b, c) => {
    const qx = Math.abs(a) - sx + r, qy = Math.abs(b) - sy + r, qz = Math.abs(c) - sz + r;
    return len(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0) - r;
  }), [x - R, y - R, z - R, x + R, y + R, z + R], { ...o, args: ['B', x, y, z, sx, sy, sz, r] });
};
export const T = (x, y, z, R, r, o) => { const m = R + r; return mk(local(x, y, z, o, (a, b, c) => len(len(a, c) - R, b) - r), [x - m, y - m, z - m, x + m, y + m, z + m], { ...o, args: ['T', x, y, z, R, r] }); };
export const Y = (x, y, z, R, h, r, o) => { // cylindre arrondi (demi-hauteur h), R2 = rayon du haut
  const m = len(Math.max(R, (o && o.R2) || 0), h), R2 = o && o.R2 !== undefined ? o.R2 : R;
  return mk(local(x, y, z, o, (a, b, c) => {
    const rr = R + (R2 - R) * Math.min(1, Math.max(0, (b + h) / (2 * h)));
    const qx = len(a, c) - rr + r, qy = Math.abs(b) - h + r;
    return (len(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r) * .92;
  }), [x - m, y - m, z - m, x + m, y + m, z + m], { ...o, args: ['Y', x, y, z, R, h, r] });
};
// F : champ libre (fonction + boîte)
export const F = (f, box, o) => mk(f, box, { ...o, args: null });

const flipB = b => b && b.endsWith('L') ? b.slice(0, -1) + 'R' : b;
function mirror(p) { // symétrie x -> -x
  const f = p.d, b = p.box;
  return { ...p, d: (x, y, z) => f(-x, y, z), box: [-b[3], b[1], b[2], -b[0], b[4], b[5]], b: flipB(p.b), m: false };
}
const smin = (a, b, k) => { if (k <= 0) return Math.min(a, b); const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * h * k / 6; };
const smax = (a, b, k) => -smin(-a, -b, k);

// bruit
const fr = Math.sin; const hash = (x, y, z) => { const s = fr(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
export function vnoise(x, y, z) {
  const X = Math.floor(x), Yy = Math.floor(y), Z = Math.floor(z); x -= X; y -= Yy; z -= Z;
  const u = x * x * (3 - 2 * x), v = y * y * (3 - 2 * y), w = z * z * (3 - 2 * z), l = (a, b, t) => a + (b - a) * t;
  return l(l(l(hash(X, Yy, Z), hash(X + 1, Yy, Z), u), l(hash(X, Yy + 1, Z), hash(X + 1, Yy + 1, Z), u), v),
    l(l(hash(X, Yy, Z + 1), hash(X + 1, Yy, Z + 1), u), l(hash(X, Yy + 1, Z + 1), hash(X + 1, Yy + 1, Z + 1), u), v), w);
}
export function worley(x, y, z) { // distance à la cellule la plus proche
  const X = Math.floor(x), Yy = Math.floor(y), Z = Math.floor(z); let m = 9;
  for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) {
    const a = X + i, b = Yy + j, c = Z + k, dx = a + hash(a, b, c) - x, dy = b + hash(a + 7.3, b, c) - y, dz = c + hash(a, b + 3.1, c) - z;
    m = Math.min(m, dx * dx + dy * dy + dz * dz);
  }
  return Math.sqrt(m);
}

function field(part) {
  const ps = part.ps, k0 = part.k ?? .06, disp = part.disp;
  return (x, y, z) => {
    let d = 1e3;
    for (const p of ps) {
      const v = p.d(x, y, z), k = p.k ?? k0;
      if (p.sub) d = smax(d, -v, k); else if (p.and) d = smax(d, v, k); else d = smin(d, v, k);
    }
    if (disp) d += disp(x, y, z, d);
    return d;
  };
}
function grad(f, x, y, z, e) {
  const gx = f(x + e, y, z) - f(x - e, y, z), gy = f(x, y + e, z) - f(x, y - e, z), gz = f(x, y, z + e) - f(x, y, z - e);
  const l = len(gx, gy, gz) || 1; return [gx / l, gy / l, gz / l, l / (2 * e)];
}

export function build(def) {
  const boneNames = Object.keys(def.bones || { root: [null, 0, 0, 0] });
  const bones = boneNames.map(n => { const b = (def.bones || { root: [null, 0, 0, 0] })[n]; return { n, p: b[0] === null ? -1 : boneNames.indexOf(b[0]), x: b[1], y: b[2], z: b[3] }; });
  const bi = n => { const i = boneNames.indexOf(n); if (i < 0) throw new Error(def.name + ' os inconnu ' + n); return i; };
  const parts = [];
  for (const q of def.parts) {
    const ps = [];
    for (const p0 of q.p) { const p = { b: q.b, c: q.c, ...p0 }; ps.push(p); if (p.m || (q.m2 && p.m !== false)) ps.push(mirror(p)); }
    parts.push({ ...q, ps });
    if (q.m) parts.push({ ...q, ps: ps.map(mirror), mir: true }); // partie entière dupliquée en miroir
  }
  for (const q of parts) if (q.paint) { let pp = []; for (const a of q.paint.p) { pp.push(a); if (a.m || q.paint.m) pp.push(mirror(a)); } if (q.mir) pp = pp.map(mirror); q.pf = field({ ps: pp, k: q.paint.k ?? .04 }); }
  const fields = parts.map(field);
  const boxes = parts.map(q => {
    const bx = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
    for (const p of q.ps) if (!p.sub && !p.and) for (let i = 0; i < 3; i++) { bx[i] = Math.min(bx[i], p.box[i]); bx[i + 3] = Math.max(bx[i + 3], p.box[i + 3]); }
    const m = (q.pad || .02) + (q.k ?? .06) * .3; for (let i = 0; i < 3; i++) { bx[i] -= m; bx[i + 3] += m; } return bx;
  });
  const all = (x, y, z) => { let d = 1e3; for (let i = 0; i < fields.length; i++) { const b = boxes[i]; if (x < b[0] - .5 || y < b[1] - .5 || z < b[2] - .5 || x > b[3] + .5 || y > b[4] + .5 || z > b[5] + .5) continue; if (parts[i].noao) continue; d = Math.min(d, fields[i](x, y, z)); } return d; };
  const aoR = def.ao ?? .35, aoS = def.aoS ?? 1;
  const V = [], I = [];
  parts.forEach((q, qi) => {
    const f = fields[qi], b = boxes[qi];
    let h = q.cell || def.cell || .05; const mx = Math.min(b[3] - b[0], b[4] - b[1], b[5] - b[2]); h = Math.min(h, mx / 5.5);
    const nx = Math.ceil((b[3] - b[0]) / h) + 3, ny = Math.ceil((b[4] - b[1]) / h) + 3, nz = Math.ceil((b[5] - b[2]) / h) + 3;
    const ox = (b[0] + b[3]) / 2 - (nx - 1) * h / 2, oy = (b[1] + b[4]) / 2 - (ny - 1) * h / 2, oz = (b[2] + b[5]) / 2 - (nz - 1) * h / 2;
    const g = new Float32Array(nx * ny * nz), id = (i, j, k) => i + nx * (j + ny * k);
    for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) g[id(i, j, k)] = f(ox + i * h, oy + j * h, oz + k * h);
    const cell = new Int32Array(nx * ny * nz).fill(-1), base = V.length;
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      let n = 0, sx = 0, sy = 0, sz = 0;
      const c = [g[id(i, j, k)], g[id(i + 1, j, k)], g[id(i, j + 1, k)], g[id(i + 1, j + 1, k)], g[id(i, j, k + 1)], g[id(i + 1, j, k + 1)], g[id(i, j + 1, k + 1)], g[id(i + 1, j + 1, k + 1)]];
      let mask = 0; for (let t = 0; t < 8; t++) if (c[t] < 0) mask |= 1 << t; if (mask === 0 || mask === 255) continue;
      for (const [a, d] of EDGES) if ((c[a] < 0) !== (c[d] < 0)) { const t = c[a] / (c[a] - c[d]); n++; sx += (a & 1) + ((d & 1) - (a & 1)) * t; sy += ((a >> 1) & 1) + (((d >> 1) & 1) - ((a >> 1) & 1)) * t; sz += (a >> 2) + ((d >> 2) - (a >> 2)) * t; }
      let x = ox + (i + sx / n) * h, y = oy + (j + sy / n) * h, z = oz + (k + sz / n) * h;
      const x0 = x, y0 = y, z0 = z;
      for (let it = 0; it < 4; it++) { const d = f(x, y, z), G = grad(f, x, y, z, h * .08), s = Math.max(-h * .5, Math.min(h * .5, d / Math.max(.4, G[3]))); x -= G[0] * s; y -= G[1] * s; z -= G[2] * s; }
      if (len(x - x0, y - y0, z - z0) > h * 1.1) { x = x0; y = y0; z = z0; }
      const G = grad(f, x, y, z, q.ne || h * .25);
      // couleur + os
      let dm = 1e9; const ds = q.ps.map(p => p.sub || p.and ? 1e9 : p.d(x, y, z)); for (const d of ds) dm = Math.min(dm, d);
      const cs = q.cs ?? .012, sk = q.sk ?? .07; let cr = 0, cg = 0, cb = 0, cw = 0, em = 0, gl = 0; const bw = new Map(); let bt = 0;
      q.ps.forEach((p, pi) => {
        if (ds[pi] > 1e8) return; const w = Math.exp(-(ds[pi] - dm) / cs), c = hex(p.c ?? 0xffffff);
        cr += c[0] * w; cg += c[1] * w; cb += c[2] * w; cw += w; em += (p.em ?? q.em ?? 0) * w; gl += (p.gl ?? q.gl ?? def.gl ?? 0) * w;
        const s = Math.exp(-(ds[pi] - dm) / (p.sk ?? sk)), B0 = p.b ? bi(p.b) : 0; bw.set(B0, (bw.get(B0) || 0) + s); bt += s;
      });
      let col = [cr / cw, cg / cw, cb / cw]; em /= cw; gl /= cw;
      if (q.cf) { const r = q.cf(x, y, z, col, G); if (r) { col = r; if (r[3] !== undefined) em = r[3]; } }
      let ao = 0, wt = 1; if (!q.nao) { for (let t = 1; t <= 5; t++) { const s = aoR * t / 5; const d = all(x + G[0] * s, y + G[1] * s, z + G[2] * s); ao += wt * Math.max(0, s - d) / s; wt *= .72; } ao /= 3; }
      if (def.ground) { const t = Math.max(0, 1 - y / (aoR * 1.2)); ao += t * .35 * (1 - G[1]) * .5; }
      ao = Math.max(0, Math.min(1, 1 - ao * .95 * aoS));
      const top = [...bw.entries()].sort((a, c) => c[1] - a[1]).slice(0, 3); const tw = top.reduce((a, c) => a + c[1], 0); while (top.length < 3) top.push([0, 0]);
      let mk2 = 0, c2 = col; if (q.pf) { const R = h * 3.2, d = q.pf(x, y, z); mk2 = Math.max(0, Math.min(1, .5 - d / (2 * R))); c2 = hex(q.paint.c); }
      cell[id(i, j, k)] = V.length;
      V.push({ c2, mk: mk2, p: [x, y, z], n: G, c: col, em, gl, ao, b: top.map(t => t[0]), w: top.map(t => t[1] / tw), sw: q.sway ? (typeof q.sway === 'function' ? q.sway(x, y, z) : q.sway) : 0 });
    }
    const quad = (a, b2, c, d, flip) => { if (a < 0 || b2 < 0 || c < 0 || d < 0) return; // coupe selon la diagonale courte
      const P = V, dd = (u, v) => len(P[u].p[0] - P[v].p[0], P[u].p[1] - P[v].p[1], P[u].p[2] - P[v].p[2]);
      const t = dd(a, c) < dd(b2, d) ? [a, b2, c, a, c, d] : [a, b2, d, b2, c, d]; if (flip) for (let i = 0; i < 6; i += 3) { const s = t[i + 1]; t[i + 1] = t[i + 2]; t[i + 2] = s; } I.push(...t); };
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
      const a = g[id(i, j, k)] < 0;
      if (a !== (g[id(i + 1, j, k)] < 0)) quad(cell[id(i, j - 1, k - 1)], cell[id(i, j, k - 1)], cell[id(i, j, k)], cell[id(i, j - 1, k)], !a);
      if (a !== (g[id(i, j + 1, k)] < 0)) quad(cell[id(i - 1, j, k - 1)], cell[id(i - 1, j, k)], cell[id(i, j, k)], cell[id(i, j, k - 1)], !a);
      if (a !== (g[id(i, j, k + 1)] < 0)) quad(cell[id(i - 1, j - 1, k)], cell[id(i, j - 1, k)], cell[id(i, j, k)], cell[id(i - 1, j, k)], !a);
    }
  });
  return { name: def.name, bones, V, I };
}
const EDGES = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];

// Empaquetage binaire : pos int16, normale int8, couleur u8 (rgb + émissif), mat u8 (brillance, balancement), os u8x3, poids u8x3
export function pack(models) {
  const head = [], chunks = []; let off = 0;
  const push = buf => { const pad = (4 - buf.byteLength % 4) % 4; chunks.push(new Uint8Array(buf.buffer, buf.byteOffset, buf.byteLength), new Uint8Array(pad)); const o = off; off += buf.byteLength + pad; return o; };
  for (const m of models) {
    const n = m.V.length, mn = [1e9, 1e9, 1e9], mxx = [-1e9, -1e9, -1e9];
    for (const v of m.V) for (let i = 0; i < 3; i++) { mn[i] = Math.min(mn[i], v.p[i]); mxx[i] = Math.max(mxx[i], v.p[i]); }
    const ctr = mn.map((v, i) => (v + mxx[i]) / 2), ext = Math.max(...mn.map((v, i) => (mxx[i] - v) / 2)) || 1;
    const P = new Int16Array(n * 3), N = new Int8Array(n * 4), K = new Uint8Array(n * 4), A = new Uint8Array(n * 4), J = new Uint8Array(n * 4), W = new Uint8Array(n * 4), Q = new Uint8Array(n * 4), T = m.L ? [...m.I, ...m.L] : m.I, X = n > 65535 ? new Uint32Array(T) : new Uint16Array(T);
    m.V.forEach((v, i) => {
      for (let t = 0; t < 3; t++) { P[i * 3 + t] = Math.round((v.p[t] - ctr[t]) / ext * 32767); N[i * 4 + t] = Math.round(v.n[t] * 127); K[i * 4 + t] = Math.round(Math.min(1, v.c[t]) * 255); J[i * 4 + t] = v.b[t]; W[i * 4 + t] = Math.round(v.w[t] * 255); }
      for (let t = 0; t < 3; t++) Q[i * 4 + t] = Math.round(v.c2[t] * 255); Q[i * 4 + 3] = Math.round(v.mk * 255); K[i * 4 + 3] = Math.round(Math.min(1, v.em) * 255); A[i * 4] = Math.round(Math.min(1, v.gl) * 255); A[i * 4 + 1] = Math.round(Math.min(1, v.sw) * 255); A[i * 4 + 2] = Math.round(v.ao * 255);
    });
    const skinned = m.bones.length > 1, painted = m.V.some(v => v.mk > 0);
    head.push({ n: m.name, v: n, i: m.I.length, l: m.L ? m.L.length : 0, u32: n > 65535, c: ctr, e: ext, mn, mx: mxx, bones: m.bones, o: [push(P), push(N), push(K), push(A), skinned ? push(J) : -1, skinned ? push(W) : -1, push(X), painted ? push(Q) : -1] });
  }
  const out = new Uint8Array(off); let o = 0; for (const c of chunks) { out.set(c, o); o += c.byteLength; }
  return { head, bin: out };
}
