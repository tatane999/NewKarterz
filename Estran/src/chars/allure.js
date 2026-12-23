// La façon de se tenir de chacun : deux attitudes au repos entre lesquelles il balance, une garde pendant le match, un rythme et un tic de tête.
import { makePose, solve, Pose, blend, mulBone, mirror, Ease } from './anim.js';
const mm = (a, b) => ({ ...a, ...b }), M = mirror;
// attitudes : cibles des mains et des pieds (m), bassin, buste, tête (degrés). La jambe porteuse est à gauche ; mirror les retourne.
const DEB = { hips: [.022, .868, 0], rot: [0, -4, 2.5], spine: [0, 2, -3], chest: [-1, 2, -2.5], head: [2, 0, 2], fL: [.085, .085, -.01], fR: [-.135, .085, .045], kR: [-.35, 0, 1], hL: [.245, .80, .03], hR: [-.255, .815, .07], eL: [.7, -.2, -.9], eR: [-.7, -.2, -.9], gL: .32, gR: .28, wL: [0, 0, 6], wR: [0, 0, -6] };
const A = {
  repos: DEB,
  hanche: mm(DEB, { hips: [.034, .862, 0], rot: [0, -10, 4.5], spine: [0, 5, -5], chest: [-3, 5, -4], hL: [.178, .955, .028], eL: [1, .1, -.35], gL: .55, wL: [0, 60, 30] }),
  hanches: mm(DEB, { hips: [0, .868, .01], rot: [0, 0, 0], spine: [-3, 0, 0], chest: [-6, 0, 0], head: [3, 0, 0], fL: [.13, .085, 0], fR: [-.13, .085, 0], hL: [.178, .955, .028], hR: [-.178, .955, .028], eL: [1, .1, -.35], eR: [-1, .1, -.35], gL: .55, gR: .55, wL: [0, 60, 30], wR: [0, -60, -30] }),
  croises: mm(DEB, { hips: [.012, .868, -.005], rot: [0, -3, 1.5], spine: [-3, 0, -1], chest: [-6, 0, -1], head: [7, 0, 2], hL: [-.040, 1.065, .150], hR: [.050, 1.030, .178], eL: [1, -.85, .05], eR: [-1, -.85, .05], gL: .62, gR: .62, wL: [0, 0, 26], wR: [0, 0, -26] }),
  poches: mm(DEB, { hips: [.02, .858, .035], rot: [-3, -6, 3], spine: [5, 3, -2], chest: [9, 3, -3], head: [-10, 0, 5], hL: [.178, .835, .055], hR: [-.178, .84, .065], eL: [.9, 0, -.8], eR: [-.9, 0, -.8], gL: .7, gR: .7 }),
  dos: mm(DEB, { hips: [.01, .872, .015], rot: [0, 0, 1], spine: [-2, 0, 0], chest: [-6, 0, 0], head: [4, 0, 0], fL: [.075, .085, 0], fR: [-.085, .085, .01], hL: [.045, .885, -.150], hR: [-.035, .905, -.160], eL: [1, -.1, -.6], eR: [-1, -.1, -.6], gL: .4, gR: .5 }),
  timide: mm(DEB, { hips: [.012, .862, -.012], rot: [4, 8, 1], spine: [5, 0, -2], chest: [7, 4, -2], head: [9, -6, 7], fL: [.055, .085, 0], fR: [-.065, .085, .03], kL: [-.25, 0, 1], kR: [.35, 0, 1], hL: [.035, .905, .165], hR: [-.02, .885, .175], eL: [.9, -.4, -.4], eR: [-.9, -.4, -.4], gL: .55, gR: .5, wL: [0, 0, -14], wR: [0, 0, 14] }),
  nuque: mm(DEB, { spine: [0, 4, -4], chest: [-5, 6, -5], head: [6, -6, 8], hR: [-.085, 1.415, -.075], eR: [-1, .55, .25], gR: .35, wR: [0, 0, -30] }),
  menton: mm(DEB, { head: [6, 6, 5], chest: [1, 0, -2], hL: [-.09, 1.075, .165], eL: [1, -.7, .1], hR: [-.055, 1.205, .160], eR: [-.55, -1, .15], gL: .45, gR: .62, wR: [0, 0, -20] }),
  lunettes: mm(DEB, { head: [5, 4, 3], chest: [1, 0, -2], hL: [-.05, 1.04, .150], eL: [1, -.8, .1], hR: [-.075, 1.285, .175], eR: [-.7, -1, .15], gL: .5, gR: .35, wR: [0, 0, -10] }),
  poing: mm(DEB, { hips: [0, .845, .01], rot: [4, -8, 0], spine: [4, 4, 0], chest: [2, 6, 0], head: [2, 0, 0], fL: [.15, .085, .03], fR: [-.15, .085, -.02], hL: [.055, 1.085, .235], hR: [-.025, 1.09, .245], eL: [1, -.5, -.2], eR: [-1, -.5, -.2], gL: .25, gR: 1 }),
  colosse: mm(DEB, { hips: [0, .862, 0], rot: [0, 0, 0], spine: [-2, 0, 0], chest: [-5, 0, 0], head: [6, 0, 0], fL: [.165, .085, 0], fR: [-.165, .085, .01], hL: [.268, .805, .06], hR: [-.268, .805, .06], eL: [1, -.1, -.6], eR: [-1, -.1, -.6], gL: .85, gR: .85 }),
  voute: mm(DEB, { hips: [.012, .845, -.03], rot: [6, 0, 1], spine: [10, 0, 0], chest: [13, 0, -1], head: [-14, 0, 3], fL: [.085, .085, 0], fR: [-.10, .085, .02], hL: [.045, .885, -.150], hR: [-.21, .85, .10], eL: [1, -.1, -.6], gL: .5, gR: .4 }),
  fiere: mm(DEB, { hips: [.036, .868, .012], rot: [0, -16, 5], spine: [-3, 7, -6], chest: [-7, 8, -4], head: [-3, 6, -3], hL: [.178, .955, .020], eL: [1, .2, -.5], gL: .6, wL: [0, 60, 30], hR: [-.245, .805, .02], fR: [-.10, .085, .085] }),
  coeur: mm(DEB, { spine: [2, 0, -2], chest: [2, 0, -3], head: [5, 0, 8], hL: [.225, .815, .085], hR: [-.070, 1.115, .148], eL: [.7, -.2, -.9], eR: [-.8, -1, -.1], gL: .3, gR: .3, wR: [0, 0, -8] }),
};
// gardes de match : genoux souples, prêt à partir
const G = {
  vif: mm(DEB, { hips: [0, .815, -.035], rot: [14, 0, 0], spine: [6, 0, 0], chest: [6, 0, 0], head: [-18, 0, 0], fL: [.155, .10, -.06], fR: [-.155, .10, .06], tL: 12, tR: 12, hL: [.27, 1.01, .15], hR: [-.27, .99, .08], eL: [.8, -.3, -.9], eR: [-.8, -.3, -.9], gL: .7, gR: .7, wL: [0, 0, 0], wR: [0, 0, 0] }),
  bas: mm(DEB, { hips: [0, .745, -.07], rot: [24, 0, 0], spine: [8, 0, 0], chest: [4, 0, 0], head: [-28, 0, 0], fL: [.215, .085, 0], fR: [-.215, .085, .02], kL: [.45, 0, 1], kR: [-.45, 0, 1], hL: [.33, .84, .22], hR: [-.33, .84, .22], eL: [1, 0, -.6], eR: [-1, 0, -.6], gL: .45, gR: .45, wL: [0, 0, 0], wR: [0, 0, 0] }),
  droit: mm(DEB, { hips: [.01, .858, -.01], rot: [4, -10, 1], spine: [1, 4, -1], chest: [0, 4, 0], head: [-3, 4, 0], fL: [.11, .085, -.05], fR: [-.12, .085, .07], hL: [.255, .85, .06], hR: [-.255, .86, .10], gL: .5, gR: .5 }),
  dogue: mm(DEB, { hips: [0, .800, -.02], rot: [16, 0, 0], spine: [8, 0, 0], chest: [8, 0, 0], head: [-26, 0, 0], fL: [.20, .085, 0], fR: [-.20, .085, .05], hL: [.35, .93, .14], hR: [-.35, .93, .14], eL: [1, .2, -.6], eR: [-1, .2, -.6], gL: .95, gR: .95, wL: [0, 0, 0], wR: [0, 0, 0] }),
};
// a : attitude de base, b : l'autre · g : garde · r : souffle (vitesse) · v : ampleur du balancement · t : inclinaison de la tête · s : sautillement
const Q = (a, b, g = 'vif', o = {}) => ({ a, b, g, r: 1, v: 1, t: 0, s: 0, ...o });
export const ALLURE = {
  malo: Q('hanches', 'repos', 'vif', { s: 1, r: 1.3, v: 1.4 }), zelie: Q('poing', 'hanches', 'bas', { r: 1.2 }), idris: Q('croises', '-poches', 'droit', { v: .5, t: -3 }), nour: Q('lunettes', 'timide', 'droit', { v: .7, t: 4 }), soizic: Q('coeur', '-repos', 'vif', { v: .8, r: .8, t: 5 }), titouan: Q('colosse', 'croises', 'dogue', { v: .6, r: .8 }), basile: Q('dos', 'repos', 'droit', { v: .4, r: .6 }),
  gwendal: Q('poches', '-nuque', 'vif', { t: 7, v: .8 }), come: Q('timide', '-timide', 'droit', { v: .8, r: 1.2, t: 5 }), youna: Q('hanche', 'nuque', 'vif', { r: 1.1, v: 1.3 }), lubin: Q('nuque', 'repos', 'vif', { s: 1.2, r: 1.5, v: 1.7, t: 5 }), anais: Q('hanche', 'croises', 'bas', { v: .8 }), karim: Q('repos', 'coeur', 'bas', { v: .7, r: .8, t: 3 }), erwan: Q('-poches', 'nuque', 'droit', { r: .6, v: .9, t: 6 }), maud: Q('fiere', 'menton', 'droit', { t: -5 }),
  felix: Q('repos', 'hanches', 'vif', { s: 1.4, r: 1.6, v: 1.5 }), awa: Q('hanche', '-hanche', 'vif', { r: 1.3, v: 1.6, t: 4 }), jos: Q('voute', 'dos', 'droit', { r: .7, v: .6 }), mei: Q('dos', 'croises', 'droit', { v: .3 }), hugo: Q('-hanche', 'poches', 'droit', { v: 1.3, t: -5 }), rose: Q('poing', 'fiere', 'vif', { r: 1.4, s: .6 }), tugdual: Q('croises', 'nuque', 'vif', { r: 1.3, v: 1.2, t: 4 }), corentin: Q('-croises', '-poches', 'vif', { r: 1.2, v: 1.1, t: -4 }),
  sami: Q('repos', '-nuque', 'droit', { r: .6, v: .8, t: 5 }), paol: Q('colosse', 'dos', 'dogue', { r: .5, v: .4 }), ines: Q('-hanche', 'poing', 'vif', { s: 1, r: 1.4, v: 1.5, t: 5 }), suzon: Q('timide', 'dos', 'droit', { r: .8, v: .7, t: 6 }), vraquier: Q('dos', 'repos', 'droit', { r: .35, v: .9, t: 7 }), octave: Q('dos', 'croises', 'droit', { v: .3, t: -2 }), bertille: Q('croises', 'hanche', 'bas', { v: .6 }), marius: Q('coeur', 'hanches', 'vif', { r: 1.1, v: 1.4, t: 4 }),
  riton: Q('colosse', 'poing', 'dogue', { r: 1.2 }), rivet: Q('hanches', '-hanche', 'bas', { v: .9 }), bleuenn: Q('-hanche', 'poing', 'vif', { r: 1.2, v: 1.2 }), rozenn: Q('menton', '-hanche', 'droit', { v: .6, t: 3 }), yvon: Q('hanche', 'repos', 'vif', { v: .9, t: 2 }), ysee: Q('fiere', 'croises', 'droit', { v: .5, t: -4 }),
};
const NOMS = ['repos', '-repos', 'hanche', '-hanche', 'croises', 'poches', '-poches', 'hanches', 'dos', 'nuque', 'menton'], GARDES = ['vif', 'vif', 'droit', 'bas'];
export function allure(d, h) { h >>>= 0; return ALLURE[d.fig] || Q(NOMS[h % 11], NOMS[(h >>> 5) % 11], (d.broad || 1) > 1.08 ? 'dogue' : GARDES[(h >>> 9) % 4], { r: .8 + (h >>> 11) % 7 * .1, v: .6 + (h >>> 13) % 8 * .1, t: (h >>> 15) % 11 - 5, s: (h >>> 17) % 4 ? 0 : 1 }); }
// chaque attitude est résolue une fois par carrure, en deux temps : inspiration, expiration
const cache = new Map();
function pose(n, l) {
  const k = n + l; let c = cache.get(k); if (c) return c; const inv = n[0] === '-', nom = inv ? n.slice(1) : n, B = A[nom] || G[nom], e = v => [v[0] * (Math.abs(v[0]) > .15 ? 1 + l * .055 : 1), v[1], v[2] + (v[2] > .12 ? l * .012 : 0)]; const s0 = { ...B, hL: e(B.hL), hR: e(B.hR) }, du = G[nom] ? .020 : .007, dm = v => [v[0], v[1] + (G[nom] ? -.012 : .008), v[2]];
  const s1 = { ...s0, hips: [B.hips[0], B.hips[1] - du, B.hips[2] - du * .4], chest: [B.chest[0] - 2, B.chest[1], B.chest[2]], hL: dm(s0.hL), hR: dm(s0.hR) }; c = [s0, s1].map(s => solve(makePose(inv ? M(makePose(s)) : s), new Pose())); cache.set(k, c); return c;
}
const Y = new Pose(), Z = new Pose();
/** Pose d'attente du personnage c à l'instant présent. */
export function tient(c, dt, P, jeu) {
  const L = c.allure, l = c.carrure, s = c.al ||= { t: 3 + (c.id0 % 70) / 12, w: 0, v: 0, p: c.id0 % 60 / 7 }; s.t -= dt; if (s.t < 0) { s.v = 1 - s.v; s.t = (s.v ? 3.5 : 6) + (c.id0 >> 3) % 40 / 10 + Math.random() * 3; } s.w += Math.max(-dt / .9, Math.min(dt / .9, s.v - s.w)); s.g = Math.max(0, Math.min(1, (s.g ?? (jeu ? 1 : 0)) + (jeu ? dt : -dt) / .35));
  s.p += dt * L.r * (jeu ? 1.9 : 1); const b = .5 + .5 * Math.sin(s.p * (jeu ? 3.6 : 1.7)), saut = !jeu && L.s ? Math.max(0, Math.sin(s.p * .8)) * L.s : 0; const met = (n, O) => { const q = pose(n, l); O.copy(q[0]); blend(O, q[1], saut > .05 ? .5 + (.5 * Math.sin(s.p * 7)) * saut : b); return O; };
  const na = c.arret ?? 9; if (na < 2.6) { met('repos', P); if (na > 1.7) blend(P, met(L.a, Y), Ease.io((na - 1.7) / .9)); } else met(L.a, P); if (s.w > 0) blend(P, met(L.b, Y), Ease.io(s.w)); if (s.g > 0) blend(P, met(L.g, Z), Ease.io(s.g)); const t = s.p, v = L.v * (1 - s.g * .7), x = Math.sin(t * .55 + 1) * v, y = Math.sin(t * .37) * v, z = Math.sin(t * .83 + 2) * v;
  mulBone(P, 1, x * .8, y * 1.6, z * .9); mulBone(P, 2, -x * .5, y * 1.2, -z * .6); mulBone(P, 3, x * 1.2, y * 2.4, 0); mulBone(P, 4, z * 1.6, y * 2.8 + x * 1.2 + (c.tic?.a || 0) * 13, (L.t + z * 1.4) * (1 - s.g * .6)); mulBone(P, 7, 0, x * 1.5, 0); mulBone(P, 11, 0, -z * 1.5, 0); return P;
}
