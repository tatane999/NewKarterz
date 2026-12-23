// Animation : clips de capture, mélanges, poses clés par cinématique inverse, regard et inclinaisons.
import * as THREE from 'three';
export const Clips = {};
let BN = 27, HIPY = .88;
export function loadClips(meta, buf) {
  HIPY = meta.hip; for (const [n, c] of Object.entries(meta.clips)) { const q = new Int16Array(buf, c.o, c.n * 21 * 4), h = new Int16Array(buf, c.o + c.n * 21 * 8, c.n * 3); Clips[n] = { n: c.n, loop: c.loop, v: c.v, q, h, dur: (c.loop ? c.n : c.n - 1) / 30, name: n }; }
}
const K = 1 / 32767;
export class Pose { constructor() { this.q = new Float32Array(BN * 4); this.h = new Float32Array(3); for (let i = 0; i < BN; i++) this.q[i * 4 + 3] = 1; this.h[1] = HIPY; } copy(o) { this.q.set(o.q); this.h.set(o.h); return this; } }
export function sample(clip, t, out) {
  const n = clip.n; let f = t * 30; if (clip.loop) { f = ((f % n) + n) % n; } else f = Math.max(0, Math.min(n - 1.0001, f)); const a = Math.floor(f), b = clip.loop ? (a + 1) % n : Math.min(n - 1, a + 1), w = f - a, q = clip.q, o = out.q;
  for (let i = 0; i < 21; i++) { const A = (a * 21 + i) * 4, B = (b * 21 + i) * 4, j = i * 4; let x0 = q[A], y0 = q[A + 1], z0 = q[A + 2], w0 = q[A + 3], x1 = q[B], y1 = q[B + 1], z1 = q[B + 2], w1 = q[B + 3]; const s = x0 * x1 + y0 * y1 + z0 * z1 + w0 * w1 < 0 ? -1 : 1; const x = x0 + (x1 * s - x0) * w, y = y0 + (y1 * s - y0) * w, z = z0 + (z1 * s - z0) * w, v = w0 + (w1 * s - w0) * w, l = 1 / Math.sqrt(x * x + y * y + z * z + v * v); o[j] = x * l; o[j + 1] = y * l; o[j + 2] = z * l; o[j + 3] = v * l; }
  for (let i = 84; i < BN * 4; i += 4) { o[i] = o[i + 1] = o[i + 2] = 0; o[i + 3] = 1; }
  for (let i = 0; i < 3; i++) out.h[i] = (clip.h[a * 3 + i] + (clip.h[b * 3 + i] - clip.h[a * 3 + i]) * w) / 4000; return out;
}
export function blend(a, b, w, mask) { // a <- mélange(a,b)
  if (w <= 0) return a; for (let i = 0; i < BN; i++) { const k = mask ? w * mask[i] : w; if (!k) continue; const j = i * 4, A = a.q, B = b.q, s = A[j] * B[j] + A[j + 1] * B[j + 1] + A[j + 2] * B[j + 2] + A[j + 3] * B[j + 3] < 0 ? -1 : 1; let x = A[j] + (B[j] * s - A[j]) * k, y = A[j + 1] + (B[j + 1] * s - A[j + 1]) * k, z = A[j + 2] + (B[j + 2] * s - A[j + 2]) * k, v = A[j + 3] + (B[j + 3] * s - A[j + 3]) * k; const l = 1 / Math.sqrt(x * x + y * y + z * z + v * v); A[j] = x * l; A[j + 1] = y * l; A[j + 2] = z * l; A[j + 3] = v * l; }
  const k = mask ? w * mask[0] : w; for (let i = 0; i < 3; i++) a.h[i] += (b.h[i] - a.h[i]) * k; return a;
}
export const B = { hips: 0, spine: 1, chest: 2, neck: 3, head: 4, shL: 5, armL: 6, foreL: 7, handL: 8, shR: 9, armR: 10, foreR: 11, handR: 12, thighL: 13, shinL: 14, footL: 15, toeL: 16, thighR: 17, shinR: 18, footR: 19, toeR: 20, fingAL: 21, fingBL: 22, thumbL: 23, fingAR: 24, fingBR: 25, thumbR: 26 };
export const UPPER = new Float32Array(27).fill(1); for (const i of [0, 13, 14, 15, 16, 17, 18, 19, 20]) UPPER[i] = 0; UPPER[1] = .5;
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), e1 = new THREE.Euler(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), v3 = new THREE.Vector3(), v4 = new THREE.Vector3(), v5 = new THREE.Vector3(), m1 = new THREE.Matrix4(), D = Math.PI / 180;
export function mulBone(p, i, x, y, z, pre = true) { const j = i * 4; q1.fromArray(p.q, j); q2.setFromEuler(e1.set(x * D, y * D, z * D, 'YXZ')); if (pre) q1.premultiply(q2); else q1.multiply(q2); q1.toArray(p.q, j); }
// fermeture des mains : 0 ouverte, 1 poing
const THUMB = [1, -1].map(s => { const c = Math.cos(42 * D), n = Math.sin(42 * D), w = (d, u, z) => new THREE.Vector3(s * (d * c + u * n), -d * n + u * c, z).normalize(); return new THREE.Quaternion().setFromUnitVectors(w(.044, -.009, .028), w(.026, -.034, -.004)); });
export function hands(p, l, r) { for (const [k, s, a, b, t] of [[l, 1, 21, 22, 23], [r, -1, 24, 25, 26]]) { const f = k; setQ(p, a, 0, 0, -s * 88 * f); setQ(p, b, 0, 0, -s * 122 * f); q1.identity().slerp(THUMB[s > 0 ? 0 : 1], Math.min(1, f * 1.1)); q1.toArray(p.q, t * 4); } }
function setQ(p, i, x, y, z) { // axe des doigts : perpendiculaire à la main dans le plan du bras (≈ axe Z monde au repos)
  q1.setFromEuler(e1.set(x * D, y * D, z * D)); q1.toArray(p.q, i * 4); }

// ---------- squelette analytique pour l'IK (repère du personnage)
let RP, RL; export function setRest(bones) { RP = bones.map(b => b[1]); RL = bones.map(b => new THREE.Vector3(b[2], b[3], b[4])); }
const WQ = Array.from({ length: 27 }, () => new THREE.Quaternion()), WP = Array.from({ length: 27 }, () => new THREE.Vector3());
export function fk(p, upto = 26) { for (let i = 0; i <= upto; i++) { const b = RP[i]; q1.fromArray(p.q, i * 4); if (b < 0) { WQ[i].copy(q1); WP[i].fromArray(p.h); } else { WQ[i].copy(WQ[b]).multiply(q1); WP[i].copy(RL[i]).applyQuaternion(WQ[b]).add(WP[b]); } } return WP; }
export const boneWorldQ = i => WQ[i];
// amène l'extrémité `c` vers la cible (repère personnage), coude/genou orienté par `pole`
export function ik(p, a, b, c, target, pole, w = 1, endDir) {
  fk(p); const A = WP[a], T = v1.copy(target); if (w < 1) T.lerpVectors(WP[c], target, w); const la = RL[b].length(), lb = RL[c].length(); const d = v2.subVectors(T, A); let L = d.length(); const mx = (la + lb) * .9995; if (L > mx) { d.multiplyScalar(mx / L); L = mx; } if (L < .05) return; d.normalize();
  const cosA = Math.max(-1, Math.min(1, (la * la + L * L - lb * lb) / (2 * la * L))), sinA = Math.sqrt(1 - cosA * cosA); const pd = v3.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(); const mid = v4.copy(A).addScaledVector(d, la * cosA).addScaledVector(pd, la * sinA); const end = v5.copy(A).addScaledVector(d, L);
  setDir(p, a, RL[b], v2.subVectors(mid, A)); fk(p, b); setDir(p, b, RL[c], v2.subVectors(end, mid));
}
const t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion();
function setDir(p, i, restChild, dir) { // rotation minimale depuis la pose courante
  const cur = t1.copy(restChild).applyQuaternion(WQ[i]).normalize(); t2.copy(dir).normalize(); Q1.setFromUnitVectors(cur, t2); Q2.copy(Q1).multiply(WQ[i]); const par = WQ[RP[i]]; Q1.copy(par).invert().multiply(Q2); Q1.toArray(p.q, i * 4); WQ[i].copy(Q2);
}
// ---------- poses clés écrites à la main : cibles des mains et des pieds, bassin, buste, tête (degrés / mètres)
const DEF = { hips: [0, .86, 0], rot: [0, 0, 0], spine: [0, 0, 0], chest: [0, 0, 0], head: [0, 0, 0], hL: [.26, .86, .06], hR: [-.26, .86, .06], fL: [.10, .085, 0], fR: [-.10, .085, 0], eL: [.6, -.3, -.9], eR: [-.6, -.3, -.9], kL: [.12, 0, 1], kR: [-.12, 0, 1], tL: 0, tR: 0, wL: [0, 0, 0], wR: [0, 0, 0], gL: .35, gR: .35, yaw: 0, local: 0 };
export function makePose(s) { const o = {}; for (const k in DEF) o[k] = s[k] ?? DEF[k]; return o; }
export const mirror = s => { const f = v => v && [-v[0], v[1], v[2]], r = v => v && [v[0], -v[1], -v[2]], o = { ...s }; for (const [a, b] of [['hL', 'hR'], ['fL', 'fR'], ['eL', 'eR'], ['kL', 'kR']]) { o[a] = f(s[b]); o[b] = f(s[a]); } o.tL = s.tR; o.tR = s.tL; o.wL = r(s.wR); o.wR = r(s.wL); o.gL = s.gR; o.gR = s.gL; o.hips = f(s.hips); for (const k of ['rot', 'spine', 'chest', 'head']) o[k] = r(s[k]); for (const k in o) if (o[k] === undefined) delete o[k]; return o; };
const lerpS = (a, b, t) => { const o = {}; for (const k in DEF) { const x = a[k], y = b[k]; o[k] = Array.isArray(x) ? [x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t, x[2] + (y[2] - x[2]) * t] : x + (y - x) * t; } return o; };
export const Ease = { lin: t => t, io: t => t * t * (3 - 2 * t), out: t => 1 - (1 - t) ** 3, in: t => t * t * t, back: t => { const c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; }, snap: t => 1 - Math.pow(2, -9 * t) * (1 - t), elastic: t => t >= 1 ? 1 : 1 - Math.pow(2, -8 * t) * Math.cos(t * 13), hold: () => 0 };
export function keyAt(keys, t) { let i = 0; while (i < keys.length - 1 && t >= keys[i + 1].t) i++; const a = keys[i], b = keys[Math.min(keys.length - 1, i + 1)]; if (a === b) return a.p; const u = Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))); return lerpS(a.p, b.p, (Ease[b.e || 'io'])(u)); }
export function keys(...l) { return l.map(([t, p, e]) => ({ t, p: makePose(p), e })); }
const vv = new THREE.Vector3(), pp = new THREE.Vector3(), rq = new THREE.Quaternion();
export function solve(s, out) {
  out.h.set(s.hips); const q = out.q; for (let i = 0; i < 27; i++) { q[i * 4] = q[i * 4 + 1] = q[i * 4 + 2] = 0; q[i * 4 + 3] = 1; }
  const E = (i, r, o = 'YXZ') => { q1.setFromEuler(e1.set(r[0] * D, r[1] * D, r[2] * D, o)); q1.toArray(q, i * 4); }; E(0, s.rot); E(1, s.spine); E(2, s.chest); E(3, [s.head[0] * .35, s.head[1] * .35, s.head[2] * .35]); E(4, [s.head[0] * .65, s.head[1] * .65, s.head[2] * .65]);
  rq.setFromEuler(e1.set(s.rot[0] * D, s.rot[1] * D, s.rot[2] * D, 'YXZ')); const H = v => { vv.fromArray(v); if (s.local) { vv.y -= .86; vv.applyQuaternion(rq); vv.x += s.hips[0]; vv.y += s.hips[1]; vv.z += s.hips[2]; } return vv.clone(); }, P = v => { pp.fromArray(v); if (s.local) pp.applyQuaternion(rq); return pp.clone(); };
  ik(out, 6, 7, 8, H(s.hL), P(s.eL)); ik(out, 10, 11, 12, H(s.hR), P(s.eR)); ik(out, 13, 14, 15, H(s.fL), P(s.kL)); ik(out, 17, 18, 19, H(s.fR), P(s.kR));
  // pieds : à plat puis pointe ; mains : orientation relative
  fk(out); for (const [i, t, th] of [[15, s.tL, 14], [19, s.tR, 18]]) { const par = WQ[RP[i]]; q2.setFromEuler(e1.set(t * D, 0, 0)); if (s.local) q2.premultiply(rq); q1.copy(par).invert().multiply(q2); q1.toArray(q, i * 4); }
  E(8, s.wL); E(12, s.wR); hands(out, s.gL, s.gR); return out;
}
