// Ce que font les gens du port quand on ne leur parle pas : un geste de métier, un outil en main, un bout de décor autour.
// i : clip d'attente, r : cadence, pas : démarche, o : outils, d : décor posé au sol, actes : gestes de temps en temps, jeu : boucle de poses.
import * as THREE from 'three'; import { Geo } from '../gfx/geo.js'; import { Clips } from '../chars/anim.js'; import { crate, bench, barrel } from '../world/props.js'; import { K, keys } from '../cine/poses.js';
const V = THREE.Vector3, Y = new V(0, 1, 0), X = new V(1, 0, 0), _a = new V(), _b = new V(), _d = new V(), cache = {};
const forme = (k, f, line = 1.3) => () => { const m = cache[k] ||= (() => { const g = new Geo(); f(g); return g.build({ line }); })(); return m.clone(); };
// tenu à deux mains : le manche va d'une main à l'autre et dépasse
const deux = (m, a, b, recul = 0) => { _d.subVectors(b, a).normalize(); m.position.copy(a).addScaledVector(_d, -recul); m.quaternion.setFromUnitVectors(Y, _d); };
const BOIS = '#a8693c', FER = '#8d96a6';
const F = {
  marteau: forme('marteau', g => { g.cyl(0, -.08, 0, .014, .34, BOIS, { s: 6 }); g.box(0, .24, 0, .05, .05, .13, FER); }),
  cle: forme('cle', g => { g.box(0, -.06, 0, .03, .26, .014, FER); g.lathe(0, .22, 0, [[.0, 0], [.036, .01], [.036, .035], [0, .045]], FER, { s: 6 }); }),
  pinceau: forme('pinceau', g => { g.cyl(0, -.10, 0, .010, .22, BOIS, { s: 5 }); g.box(0, .12, 0, .045, .05, .018, FER); g.box(0, .17, 0, .045, .06, .018, '#ffc81f', { t: .3 }); }),
  bol: forme('bol', g => { g.lathe(0, 0, 0, [[.05, 0], [.12, .04], [.155, .12], [.16, .125], [.145, .125], [.12, .10, '#f6dfa0'], [0, .105]], '#f4efe0', { s: 14 }); g.lathe(0, .07, 0, [[.139, 0], [.147, .02], [.151, .03]], '#2f6fa8', { s: 14 }); }),
  louche: forme('louche', g => { g.cyl(0, 0, 0, .010, .30, BOIS, { s: 5 }); g.ball(0, .0, 0, .028, BOIS, { s: 6, e: 4 }); }),
  gaufre: forme('gaufre', g => { g.box(0, 0, 0, .13, .20, .025, '#e2a04a'); for (let i = 0; i < 3; i++) g.box(0, .04 + i * .055, .013, .11, .012, .008, '#b8732a'); for (let i = 0; i < 2; i++) g.box(-.025 + i * .05, .015, .013, .012, .17, .008, '#b8732a'); g.box(0, -.03, 0, .14, .09, .032, '#fbf6e8'); }),
  carnet: forme('carnet', g => { g.box(0, 0, 0, .15, .02, .20, '#c43a4a', { top: '#fbf6e8' }); g.box(0, .02, .02, .11, .003, .008, '#4b5a86'); g.box(0, .02, -.02, .11, .003, .008, '#4b5a86'); g.box(0, .02, .06, .08, .003, .008, '#4b5a86'); }),
  crayon: forme('crayon', g => { g.cyl(0, -.07, 0, .007, .14, '#ffc81f', { s: 5 }); }),
  balai: forme('balai', g => { g.cyl(0, 0, 0, .014, 1.18, BOIS, { s: 6 }); g.box(0, 1.16, 0, .30, .05, .07, '#7a4a2c'); g.box(0, 1.20, 0, .30, .14, .07, '#d9b35a', { t: -.15 }); }),
  canne: forme('canne', g => { g.tube([[0, 0, 0], [0, .9, 0], [0, 1.9, .0], [0, 2.7, -.10]], .011, '#3a4562', { s: 5 }); g.cyl(0, -.02, 0, .018, .3, '#c9925a', { s: 6 }); g.at(0, .34, .035, 0, 1, 0, 1.57); g.cyl(0, -.025, 0, .035, .05, '#8d96a6', { s: 8 }); g.up(); }),
  corde: forme('corde', g => { for (let i = 0; i < 4; i++) { const r = .10 + (i % 2) * .012; g.tube(Array.from({ length: 13 }, (_, k) => [Math.cos(k / 6 * Math.PI) * r, -.12 + Math.sin(k / 6 * Math.PI) * r * 1.35, (i - 1.5) * .022]), .013, i % 2 ? '#d9c79a' : '#c9b382', { s: 4 }); } }),
  brin: forme('brin', g => { g.cyl(0, 0, 0, .012, 1, '#d9c79a', { s: 4 }); }, 1),
  canneverre: forme('canneverre', g => { g.cyl(0, 0, 0, .012, 1.05, FER, { s: 6 }); g.ball(0, 1.12, 0, .085, '#ffb04a', { s: 9 }); g.ball(0, 1.10, 0, .05, '#fff0b0', { s: 7 }); }),
  tasse: forme('tasse', g => { g.lathe(0, 0, 0, [[.03, 0], [.04, .01], [.045, .08], [.038, .08], [.034, .06, '#3b241a'], [0, .06]], '#fbf6e8', { s: 9 }); g.tube([[.04, .065, 0], [.075, .055, 0], [.07, .025, 0], [.04, .02, 0]], .007, '#fbf6e8', { s: 4 }); }),
  canneMarche: forme('canneMarche', g => { g.cyl(0, 0, 0, .014, 1, '#6a452c', { s: 6 }); g.tube([[0, .98, 0], [0, 1.05, .02], [0, 1.06, .08], [0, 1.02, .11]], .016, '#6a452c', { s: 6 }); }),
  aiguille: forme('aiguille', g => { g.box(0, -.09, 0, .022, .2, .008, '#e8c46a', { t: .5 }); }),
};
// l'accordéon s'ouvre et se ferme entre les deux mains
const accordeon = () => { const G = new THREE.Group(), c = s => forme('accC' + s, g => { g.box(0, -.17, 0, .09, .34, .19, s > 0 ? '#c43a4a' : '#a82f3f'); g.box(0, -.18, 0, .10, .03, .20, '#f0b62a'); g.box(0, .15, 0, .10, .03, .20, '#f0b62a'); for (let i = 0; i < 5; i++) g.box(s * .05, -.13 + i * .055, .05, .02, .035, .05, '#fbf6e8'); })(), s = forme('accS', g => { for (let i = 0; i < 8; i++) g.box((i + .5) / 8 - .5, -.155, 0, .07, .31, .17, i % 2 ? '#2a2230' : '#5a3a4a'); })(); const a = c(1), b = c(-1); G.add(a, b, s); G.pose = (l, r) => { _d.subVectors(l, r); const n = _d.length(); _d.normalize(); G.position.addVectors(l, r).multiplyScalar(.5); G.position.z += .02; G.quaternion.setFromUnitVectors(X, _d); const w = Math.max(.12, n - .06); a.position.x = w / 2 + .03; b.position.x = -w / 2 - .03; s.scale.x = w; }; return G; };
const sol = (k, f) => forme('sol_' + k, f, 1.5);
const D = {
  etabli: sol('etabli', g => { for (const s of [-.5, .5]) for (const k of [-1, 1]) g.box(s, 0, .52 + k * .17, .06, .68, .06, BOIS, { rx: -k * .16 }); g.box(0, .66, .52, 1.5, .06, .34, '#c98f56'); g.box(.35, .72, .56, .5, .09, .09, '#8a5a34'); for (let i = 0; i < 4; i++) g.cyl(-.42 + i * .07, .72, .44 + (i % 2) * .08, .008, .05, FER, { s: 4 }); }),
  huitres: sol('huitres', g => { g.box(0, 0, .55, 1.5, .78, .55, '#7f8fa8', { top: '#dfeaf0' }); for (let i = 0; i < 22; i++) g.ball(-.58 + (i % 8) * .165, .80, .40 + (i % 3) * .14, .055, ['#b8b2a2', '#8f8a80', '#cfc9b8'][i % 3], { sy: .4, s: 6, e: 3 }); crate(g, -1.05, 0, .35, .3, '#c98f56', { w: .5, d: .4, h: .3 }); crate(g, -1.05, .30, .35, .1, '#b87f48', { w: .5, d: .4, h: .3 }); }),
  chaise: sol('chaise', g => { const c = '#ffc81f'; for (const x of [-.19, .19]) { g.box(x, 0, .10, .04, .42, .04, BOIS); g.box(x, 0, -.24, .04, .86, .04, BOIS); } g.box(0, .40, -.07, .44, .04, .40, c); g.box(0, .62, -.245, .40, .20, .03, c); }),
  caisse: sol('caisse', g => { crate(g, 0, 0, -.10, .12, '#c98f56', { w: .62, h: .40, d: .46 }); }),
  rocher: sol('rocher', g => { g.ball(0, .02, -.14, .40, '#8a8f8a', { sy: .82, s: 7, e: 4 }); g.ball(.34, 0, -.3, .24, '#7a807c', { sy: .7, s: 6, e: 4 }); g.ball(-.1, .22, -.42, .2, '#5f8a5a', { sy: .6, s: 6, e: 4 }); }),
  filets: sol('filets', g => { for (let i = 0; i < 9; i++) { const a = i * 2.4, r = .1 + i * .055; g.tube(Array.from({ length: 9 }, (_, k) => [Math.cos(a + k * .7) * r + .1, .06 + (8 - i) * .035 + Math.sin(k * 2.1) * .03, .62 + Math.sin(a + k * .7) * r * .8]), .022, i % 2 ? '#3f7f8a' : '#4f929c', { s: 4 }); } for (let i = 0; i < 6; i++) g.ball(-.3 + i * .15, .12 + (i % 2) * .1, .45 + (i % 3) * .2, .06, '#f0b62a', { e: 4, s: 7 }); g.box(-.7, 0, .5, .36, .3, .3, '#e8412c', { top: '#7a241c' }); }),
  petrin: sol('petrin', g => { g.box(0, 0, .52, 1.3, .80, .5, '#b9794a', { top: '#f4efe0' }); g.ball(.0, .82, .46, .15, '#fbeccb', { sy: .55, s: 9 }); for (let i = 0; i < 3; i++) g.ball(-.42, .84, .38 + i * .15, .07, '#e0a050', { sy: .6, s: 7 }); }),
  planche: sol('planche', g => { g.at(.62, 0, -.12, -.25, 1, -.08); g.lathe(0, 0, 0, [[.0, 0], [.13, .12], [.24, .55], [.26, 1.0], [.22, 1.55], [.10, 1.98], [0, 2.08]], '#fbf6e8', { s: 12, sx: 1 }); g.up(); }),
  seau: sol('seau', g => { g.lathe(.5, 0, .1, [[.11, 0], [.15, .28], [.16, .29], [.13, .28], [.12, .2, '#3f6f8f'], [0, .2]], '#8fa9b8', { s: 10 }); g.tube([[.36, .28, .1], [.5, .42, .1], [.64, .28, .1]], .01, '#5c6476', { s: 4 }); crate(g, -.6, 0, -.05, .2, '#c98f56', { w: .4, d: .3, h: .24, fish: 1 }); }),
  pots: sol('pots', g => { [['#e8412c', .3, .2], ['#2f6fa8', .52, .02], ['#fbf6e8', .42, -.22]].forEach(([c, x, z]) => { g.cyl(x, 0, z, .09, .17, '#aab4c4', { s: 9 }); g.lathe(x, .15, z, [[.092, 0], [.094, .03], [.07, .032], [0, .032]], c, { s: 9 }); }); }),
  four: sol('four', g => { g.lathe(.75, 0, .35, [[.36, 0], [.38, .6], [.30, .86], [.16, .98], [.12, 1.25], [0, 1.25]], '#b5563f', { s: 12 }); g.box(.44, .34, .52, .24, .24, .1, '#ffb04a', { ry: -.9 }); }),
  tas: sol('tas', g => { crate(g, .8, 0, .1, .1, '#c98f56'); crate(g, .82, .42, .06, -.15, '#b87f48'); crate(g, .75, .84, .1, .2, '#d9a066', { fish: 1 }); crate(g, -.75, 0, .2, -.2, '#b87f48', { fish: 1 }); }),
  partition: sol('partition', g => { g.cyl(0, 0, .62, .014, 1.0, '#3a4562', { s: 5 }); for (let i = 0; i < 3; i++) g.box(Math.cos(i * 2.1) * .1, 0, .62 + Math.sin(i * 2.1) * .1, .2, .015, .02, '#3a4562', { ry: -i * 2.1 }); g.box(0, .98, .64, .36, .26, .015, '#fbf6e8', { rx: .3 }); for (let i = 0; i < 4; i++) g.box(0, 1.02 + i * .05, .625 + i * .016, .28, .006, .01, '#4b5a86', { rx: .3 }); }),
};
const P = o => ({ ...K.debout, ...o });
const JEU = {
  accordeon: keys([0, P({ hL: [.20, 1.08, .24], hR: [-.20, 1.10, .24], eL: [1, -.6, -.4], eR: [-1, -.6, -.4], gL: .5, gR: .5, chest: [2, -5, -2], head: [10, -8, -5] })], [1.0, P({ hL: [.40, 1.04, .22], hR: [-.30, 1.12, .23], eL: [1, -.5, -.5], eR: [-1, -.5, -.5], gL: .5, gR: .5, chest: [-3, 5, 3], head: [4, 8, 6] }), 'io'], [2.0, P({ hL: [.20, 1.08, .24], hR: [-.20, 1.10, .24], eL: [1, -.6, -.4], eR: [-1, -.6, -.4], gL: .5, gR: .5, chest: [2, -5, -2], head: [10, -8, -5] }), 'io']),
  chante: keys([0, P({ hR: [-.05, 1.16, .20], eR: [-1, -.7, -.2], gR: .1, hL: [.36, 1.02, .26], eL: [1, -.6, -.4], gL: .05, chest: [-6, 0, 0], head: [-6, 0, 3] })], [1.6, P({ hR: [-.05, 1.18, .20], eR: [-1, -.7, -.2], gR: .1, hL: [.56, 1.26, .24], eL: [1, -.6, -.4], gL: .0, chest: [-11, 6, 0], head: [-12, 6, -3] }), 'io'], [3.2, P({ hR: [-.05, 1.16, .20], eR: [-1, -.7, -.2], gR: .1, hL: [.36, 1.02, .26], eL: [1, -.6, -.4], gL: .05, chest: [-6, 0, 0], head: [-6, 0, 3] }), 'io']),
};
const main = (n, d = 1, g = 1) => ({ f: F[n], main: d, garde: g }), O = {
  marteau: main('marteau'), cle: main('cle'), pinceau: main('pinceau'), pinceauG: main('pinceau', 0), gaufre: main('gaufre'), aiguille: main('aiguille'), tasse: main('tasse', 0), crayon: main('crayon', 1),
  carnet: { f: F.carnet, s: (m, l) => { m.position.copy(l); m.position.y += .03; m.position.z += .05; m.position.x -= .05; m.rotation.set(.5, 0, 0); } },
  bol: { f: F.bol, s: (m, l) => { m.position.copy(l); m.position.y -= .06; m.position.x -= .10; m.position.z += .05; } },
  louche: { f: F.louche, s: (m, l, r) => { _a.copy(l); _a.x -= .10; _a.z += .05; _a.y -= .01; deux(m, _a, r); } },
  balai: { f: F.balai, s: (m, l, r) => { l.y > r.y ? deux(m, l, r, .1) : deux(m, r, l, .1); } },
  canne: { f: F.canne, s: (m, l, r) => { const a = l.z < r.z ? l : r; _b.copy(a); _b.y += .42; _b.z += .9; deux(m, a, _b, .15); } },
  corde: { f: F.corde, s: (m, l) => { m.position.copy(l); } }, brin: { f: F.brin, s: (m, l, r) => { deux(m, l, r); m.scale.y = Math.max(.05, l.distanceTo(r)); } },
  verre: { f: F.canneverre, s: (m, l, r) => { _b.copy(r); _b.y -= .35; _b.z += .9; deux(m, r, _b, .25); } },
  canneMarche: { f: F.canneMarche, garde: 1, s: (m, l, r) => { m.position.set(r.x - .03, 0, r.z + .03); m.scale.y = Math.max(.4, r.y); m.quaternion.identity(); } },
  accordeon: { f: accordeon, garde: 1, s: (m, l, r) => m.pose(l, r) },
};
export const METIERS = {
  zelie: { i: 'ado', actes: ['genoux', 'etire'] }, gwendal: { i: 'assis', d: 'caisse', actes: ['etire'], pas: 'pascool' }, nour: { i: 'mange', r: .6, o: ['carnet', 'crayon'] }, youna: { i: 'dame', pas: 'pascool', actes: ['montre'] },
  soizic: { i: 'marteau', o: ['marteau'], d: 'etabli' }, titouan: { actes: ['epaules', 'etire'] }, basile: { i: 'piano', r: .55, d: 'huitres' }, come: { i: 'pensif', d: 'rocher' }, lubin: { partout: 1, i: 'mange', o: ['gaufre'], pas: 'pasenfant' }, idris: { i: 'ready' },
  mei: { i: 'dame', actes: ['epaules'] }, tugdual: { i: 'ado', actes: ['argue', 'epaules'] }, corentin: { i: 'ado', actes: ['argue', 'montre'] }, hugo: { jeu: 'accordeon', o: ['accordeon'], d: 'partition' }, marius: { jeu: 'chante' }, felix: { dos: 1 }, ines: { i: 'assis', actes: ['laugh', 'wave'] },
  anais: { i: 'piano', r: .8, d: 'petrin' }, karim: { i: 'corde', o: ['corde', 'brin'], d: 'filets' }, maud: { i: 'ecrit', o: ['pinceau'], d: 'pots' }, bertille: { i: 'melange', r: .5, o: ['verre'], d: 'four' }, sami: { i: 'corde', o: ['corde', 'brin'] }, rose: { i: 'ready', actes: ['argue', 'montre'] },
  jos: { i: 'assis', d: 'chaise', pas: 'pasvieux' }, erwan: { i: 'costaud', d: 'planche', pas: 'pascool' }, riton: { i: 'costaud', d: 'tas', actes: ['flex'] }, rivet: { i: 'marteau', o: ['cle'], d: 'etabli' }, bleuenn: { i: 'dame', actes: ['argue', 'montre'] }, paol: { i: 'costaud' }, vraquier: { i: 'idle', r: .25 },
  suzon: { i: 'melange', o: ['bol', 'louche'], pas: 'pasvieux' }, rozenn: { pas: 'pasvieux' }, octave: { i: 'dame', actes: ['epaules'] },
};
// habille un personnage de son occupation ; ici : au poste de travail (outils et décor), sinon simple attente
export function occupe(c, q, ici, pere, sol) {
  range(c); q ||= {}; ici ||= q.partout; c.met = q; c.pas = q.pas ? Clips[q.pas] : null; c.idle = ici && q.i || (q.i && !{ assis: 1, pensif: 1, marteau: 1, piano: 1, melange: 1, corde: 1, mange: 1, ecrit: 1, peche: 1, balai: 1, boit: 1 }[q.i] ? q.i : 'idle'); c.idleR = q.r || 1; c.fist = [.45, .45]; if (!ici) return;
  if (q.o) { c.outils = q.o.map(n => { const o = O[n], m = o.f(); m.o = o; if (o.s) c.root.add(m); else { const k = o.main; c.bones[k ? 12 : 8].add(m); m.position.set((k ? -1 : 1) * .05, -.045, 0); m.rotation.set(1.57, 0, 0); c.fist[k ? 1 : 0] = .95; } return m; }); if (q.o.length > 1 || O[q.o[0]].s) c.fist = [.9, .9]; }
  if (q.d) { const m = c.decor = D[q.d](); m.position.copy(c.root.position); if (sol != null) m.position.y = sol; m.rotation.y = c.root.rotation.y; pere.add(m); }
}
export function range(c) { c.outils?.forEach(m => m.removeFromParent()); c.outils = null; c.decor?.removeFromParent(); c.decor = null; }
const _l = new V(), _r = new V();
// après la pose : les outils suivent les mains
export function outille(c, libre) {
  const q = c.met; if (q?.jeu && libre && !c.act) c.play(JEU[q.jeu], { loop: 1, upper: 1, fin: .5, fout: .4 }); if (c.decor) c.decor.visible = c.root.visible || c.decorV; const L = c.outils; if (!L) return; let fait = 0;
  for (const m of L) { m.visible = libre || !!m.o.garde; if (!m.o.s || !m.visible) continue; if (!fait) { fait = 1; c.root.updateWorldMatrix(true, true); c.root.worldToLocal(_l.setFromMatrixPosition(c.bones[8].matrixWorld)); c.root.worldToLocal(_r.setFromMatrixPosition(c.bones[12].matrixWorld)); } m.o.s(m, _l, _r); }
}
