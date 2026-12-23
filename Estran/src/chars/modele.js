// Un personnage = des pièces modélisées dans Blender (tête, corps, vêtements, accessoires) + une coiffure sculptée en jeu, fondues en un seul maillage par finesse.
import * as THREE from 'three'; import { coiffure, poseCranes } from './coiffures.js'; import { setRest } from './anim.js';
let META, BUF; export const os = () => META.bones;
export function loadBody(meta, buf) { META = meta; BUF = buf; setRest(meta.bones); poseCranes(new Uint16Array(buf, ...meta.crane.g), new Uint16Array(buf, ...meta.crane.f)); }
const V = (T, [o, l], n) => new T(BUF, o, n);
const CHAPEAU = ['bonnet', 'casquette', 'marin'], ACC = { bonnet: ['bonnet_a', 'bonnet_b'], casquette: ['casquette_a', 'casquette_b'], marin: ['marin_a', 'marin_b', 'marin_c'], bandeau: ['bandeau_a'], lunettes: ['lunettes_a', 'lunettes_v'], lunettes_mer: ['mer_a', 'mer_b', 'mer_v'], barbe: ['barbe'] };
/** Morphologie : quel corps, quelle tête. */
export function morpho(d) { const f = d.face || {}, fille = !!f.girl, h = d.h || 1.62; return { s: fille ? 'f' : 'g', tete: fille ? (f.wrinkles || f.eye === 'vieux' ? 'ancienne' : 'fille') : f.wrinkles || f.eye === 'vieux' ? 'ancien' : (d.broad || 1) > 1.1 ? 'costaud' : h < 1.5 ? 'enfant' : 'garcon' }; }
/** Liste des pièces selon la tenue. o : manches (longues), gants, pantalon, rond (col), poignets */
export function pieces(d, o) {
  const { s, tete } = morpho(d), p = n => s + '_' + n, L = ['t_' + tete, p('cou'), p('maillot'), p(o.rond ? 'rond' : 'col'), p('chaussures')], ras = d.hair === 'rase' || d.hair === 'crete'; L.push((ras ? 't_ras_' : 't_dessous_') + s);
  L.push(p(o.manches ? 'manches' : 'bras'), p(o.gants ? 'gants' : 'mains')); if (o.pantalon) L.push(p('pantalon')); else L.push(p('short'), p('jambes'), p('chaussettes')); for (const a of d.acc || []) for (const q of ACC[a] || []) L.push('a_' + q); return L;
}
const cache = new Map();
export function geometrie(d, o, lod) {
  const L = pieces(d, o), chap = (d.acc || []).some(a => CHAPEAU.includes(a)), graine = (d.seed || 0) % 6, { s } = morpho(d), k = [L.join(), d.hair, graine, chap ? 1 : 0, lod].join('|'); let g = cache.get(k); if (g) { g.userData.n++; return g; }
  const H = coiffure(d.hair, s, 7 + graine, lod, chap), T = L.map(n => { const m = META.p[n]; if (!m) throw new Error('pièce ' + n); const [io, ic] = m.i[lod], I = ic ? new Uint16Array(BUF, io, ic) : new Uint16Array(0); let R = null, nv = m.n; if (lod) { R = new Int32Array(m.n).fill(-1); nv = 0; for (const i of I) if (R[i] < 0) R[i] = nv++; } return { m, I, R, nv }; });
  let nv = H.n, ni = H.idx.length; for (const t of T) { nv += t.nv; ni += t.I.length; } const pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), out = new Int8Array(nv * 4), mat = new Uint8Array(nv * 4), ex = new Int8Array(nv * 4), si = new Uint8Array(nv * 4), sw = new Uint8Array(nv * 4), idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, q = 0;
  const serre = d.hair === 'crete' || d.hair === 'rase' ? .0105 : 0;
  for (const { m, I, R, nv: n } of T) { const bd = serre && m === META.p.a_bandeau_a ? serre : 0; const P = V(Int16Array, m.pos, m.n * 3), N = V(Int8Array, m.nor, m.n * 3), O = V(Int8Array, m.out, m.n * 3), M = V(Uint8Array, m.mat, m.n * 2), E = V(Int8Array, m.ex, m.n * 4), J = V(Uint8Array, m.si, m.n * 4), W = V(Uint8Array, m.sw, m.n * 4);
    for (let i = 0; i < m.n; i++) { const j = R ? R[i] : i; if (j < 0) continue; const a = v + j; for (let c = 0; c < 3; c++) { pos[a * 3 + c] = P[i * 3 + c] / 16000; nor[a * 4 + c] = N[i * 3 + c]; out[a * 4 + c] = O[i * 3 + c]; } if (bd) { const x = pos[a * 3], z = pos[a * 3 + 2] + .02, l = Math.hypot(x, z) || 1, k = 1 - bd / l; pos[a * 3] = x * k; pos[a * 3 + 2] = z * k - .02; } mat[a * 4] = M[i * 2]; mat[a * 4 + 1] = M[i * 2 + 1]; for (let c = 0; c < 4; c++) { ex[a * 4 + c] = E[i * 4 + c]; si[a * 4 + c] = J[i * 4 + c]; sw[a * 4 + c] = W[i * 4 + c]; } }
    for (let i = 0; i < I.length; i++) idx[q + i] = (R ? R[I[i]] : I[i]) + v; q += I.length; v += n; }
  pos.set(H.pos, v * 3); for (let i = 0; i < H.n; i++) { const a = v + i; for (let c = 0; c < 3; c++) { nor[a * 4 + c] = H.nor[i * 3 + c]; out[a * 4 + c] = H.out[i * 3 + c]; } mat[a * 4] = H.mat[i]; mat[a * 4 + 1] = H.ao[i] * 255; } ex.set(H.ex, v * 4); si.set(H.si, v * 4); sw.set(H.sw, v * 4); for (let i = 0; i < H.idx.length; i++) idx[q + i] = H.idx[i] + v;
  g = new THREE.BufferGeometry(); const at = (n, a, z, nn) => g.setAttribute(n, new THREE.BufferAttribute(a, z, nn)); at('position', pos, 3); at('normal', nor, 4, true); at('aOut', out, 4, true); at('aMat', mat, 4); at('aEx', ex, 4, true); at('skinIndex', si, 4); at('skinWeight', sw, 4, true); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 3.2); g.userData = { n: 1, ch: H.ch, k, tris: ni / 3 }; cache.set(k, g); return g;
}
export const enCache = (d, o, lod) => { const L = pieces(d, o), chap = (d.acc || []).some(a => CHAPEAU.includes(a)); return cache.has([L.join(), d.hair, (d.seed || 0) % 6, chap ? 1 : 0, lod].join('|')); };
export function rend(g) { if (!g) return; g.userData.n--; if (cache.size > 90) for (const [k, x] of cache) if (x.userData.n <= 0) { x.dispose(); cache.delete(k); if (cache.size < 70) break; } }
/** Chaînes de cheveux (identiques pour toutes les finesses). */
const chs = new Map(); export function chaines(d) { const { s } = morpho(d), chap = (d.acc || []).some(a => CHAPEAU.includes(a)), k = [d.hair, s, (d.seed || 0) % 6, chap].join(); let c = chs.get(k); if (!c) chs.set(k, c = coiffure(d.hair, s, 7 + (d.seed || 0) % 6, 0, chap).ch); return c; }
