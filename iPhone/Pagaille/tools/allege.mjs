// Allègement des modèles : moins de triangles là où l'œil ne voit rien, et une version très légère pour les ombres.
import { MeshoptSimplifier as M } from './meshopt_simplifier.mjs';
await M.ready; M.useExperimentalFeatures = true;
export function allege(m, k, err = .012, kOmbre = .16) {
  const n = m.V.length, P = new Float32Array(n * 3), A = new Float32Array(n * 9), I = new Uint32Array(m.I); m.V.forEach((v, i) => { P.set(v.p, i * 3); const c = v.mk > .5 ? v.c2 : v.c; A.set([v.n[0], v.n[1], v.n[2], c[0], c[1], c[2], v.mk, v.ao, v.em], i * 9); });
  const [J] = M.simplifyWithAttributes(I, P, 3, A, 9, [.35, .35, .35, 1.1, 1.1, 1.1, 1.6, .25, .8], null, Math.floor(I.length * k / 3) * 3, err, []); const map = new Map(), V = []; const X = Array.from(J, i => { let q = map.get(i); if (q === undefined) { q = V.length; map.set(i, q); V.push(m.V[i]); } return q; });
  const P2 = new Float32Array(V.length * 3); V.forEach((v, i) => P2.set(v.p, i * 3)); const [L] = M.simplify(new Uint32Array(X), P2, 3, Math.floor(I.length * k * kOmbre / 3) * 3, .06, []); m.V = V; m.I = X; m.L = Array.from(L); return m;
}
