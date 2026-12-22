// Gestes de conversation posés à la main : lisibles en gros plan, jamais devant le visage.
import { K, keys } from '../cine/poses.js'; const B = K.debout, bas = { hL: [.33, .84, .06], hR: [-.33, .84, .06], gL: .7, gR: .7 }, P = o => ({ ...B, ...bas, ...o });
const G = {
  repos: [3, P({ chest: [-1, 0, 0] }), P({ chest: [1, 1, 0], head: [6, 0, 1] })],
  ouverte: [2.4, P({ hR: [-.33, .98, .30], eR: [-1, -.7, -.4], wR: [0, 0, 0], gR: .12, chest: [0, -4, 0] }), P({ hR: [-.40, 1.05, .33], eR: [-1, -.7, -.4], gR: .05, chest: [2, -7, 0], head: [6, 4, 2] })],
  deux: [2.2, P({ hL: [.32, .98, .28], hR: [-.32, .98, .28], eL: [1, -.7, -.4], eR: [-1, -.7, -.4], gL: .1, gR: .1 }), P({ hL: [.42, 1.05, .28], hR: [-.42, 1.05, .28], eL: [1, -.7, -.4], eR: [-1, -.7, -.4], gL: .05, gR: .05, chest: [-3, 0, 0], head: [7, 0, 0] })],
  hanches: [2.8, P({ hL: [.26, .97, .07], hR: [-.26, .97, .07], eL: [1, .1, -.7], eR: [-1, .1, -.7], gL: 1, gR: 1, chest: [-5, 0, 0] }), P({ hL: [.26, .97, .07], hR: [-.26, .97, .07], eL: [1, .1, -.7], eR: [-1, .1, -.7], gL: 1, gR: 1, chest: [-1, 5, 0], head: [7, -4, 3] })],
  hanche: [2.6, P({ hL: [.26, .97, .07], eL: [1, .1, -.7], gL: 1, chest: [-3, 0, 2], hR: [-.33, .92, .22], gR: .2 }), P({ hL: [.26, .97, .07], eL: [1, .1, -.7], gL: 1, chest: [-1, -5, 2], hR: [-.40, 1.02, .30], eR: [-1, -.7, -.4], gR: .1, head: [6, 5, -2] })],
  croise: [3.2, P({ hL: [-.13, 1.10, .19], hR: [.13, 1.13, .22], eL: [.7, -1, -.1], eR: [-.7, -1, -.1], chest: [-4, 0, 0], gL: .7, gR: .7 }), P({ hL: [-.13, 1.11, .19], hR: [.13, 1.14, .22], eL: [.7, -1, -.1], eR: [-.7, -1, -.1], chest: [-1, 3, 0], gL: .7, gR: .7, head: [7, -3, 2] })],
  wave: [.8, P({ hR: [-.46, 1.60, .12], eR: [-1, -.6, 0], gR: 0, chest: [-5, 0, 3] }), P({ hR: [-.62, 1.52, .12], eR: [-1, -.6, 0], gR: 0, chest: [-5, 0, 5] })],
  argue: [1.1, P({ hL: [.44, 1.10, .26], hR: [-.44, 1.10, .26], eL: [1, -.6, -.3], eR: [-1, -.6, -.3], gL: .1, gR: .1, chest: [10, 0, 0], head: [-4, 0, 0] }), P({ hL: [.52, .94, .20], hR: [-.52, .94, .20], eL: [1, -.6, -.3], eR: [-1, -.6, -.3], gL: .3, gR: .3, chest: [13, 4, 0], head: [-7, -3, 0] })],
  flex: [1.4, P({ hR: [-.40, 1.34, .16], eR: [-1, -.8, 0], gR: 1, hL: [.26, .97, .07], eL: [1, .1, -.7], chest: [-6, -8, 0] }), P({ hR: [-.38, 1.40, .14], eR: [-1, -.8, 0], gR: 1, hL: [.26, .97, .07], eL: [1, .1, -.7], chest: [-9, -10, 0] })],
  geste: [2, P({ hR: [-.40, 1.05, .33], eR: [-1, -.7, -.4], gR: .1 }), P({ hR: [-.46, 1.08, .28], eR: [-1, -.7, -.4], gR: .1, chest: [0, -6, 0] })],
};
const CALME = ['repos', 'hanche', 'ouverte', 'croise', 'hanches', 'deux'], cache = {};
// boucle aller-retour entre deux poses ; chaque personne garde ses habitudes
export function mime(A, nom, n = 0) { const k = G[nom] ? nom : CALME[(n + (A.def.seed || 0) * 2 + A.def.nom.length) % CALME.length], [d, a, b] = G[k], q = cache[k] ||= keys([0, a], [d / 2, b, 'io'], [d, a, 'io']); return A.play(q, { fin: .28, fout: .4, upper: 1, loop: 1 }); }
export const aMime = n => !!G[n];
