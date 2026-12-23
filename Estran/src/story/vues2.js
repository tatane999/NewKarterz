// Les grandes scènes de Kerhalen : l'eau qui passe une trappe, la roue à deux, les trente bassins, la forêt noire, la fête.
import * as THREE from 'three'; import { keys, mirror } from '../chars/anim.js'; import { BASSINS } from '../world/marais.js';
const V = THREE.Vector3, PI = Math.PI, io = u => u * u * (3 - 2 * u), lerp = (a, b, u) => a.map((q, i) => q + (b[i] - q) * u);
// un petit film dans le lieu même : plans = [début, durée, p, p2, l, l2, focale] en secondes ; à chaque image, f(t)
export function film(S, D, T, plans, f) {
  if (S.app.auto === 1) { f?.(T, .1); return Promise.resolve(); } let t = 0, i = -1;
  return new Promise(r => { S.camFn = dt => { t += dt; const k = plans.findLastIndex(p => t >= p[0]), p = plans[k], u = io(Math.min(1, (t - p[0]) / p[1])); if (k !== i) { i = k; S.coupe = true; } S.cam.p.set(...lerp(p[2], p[3], u)); S.cam.l.set(...lerp(p[4], p[5], u)); S.cam.f = p[6]; f?.(t, dt); if (t >= T || D?.saute || S.mort) { if (t < T) f?.(T, .1); S.camFn = null; S.coupe = true; if (D) D.shot = null; r(); } }; });
}
// ---------- la trappe se lève : on suit l'eau
const VUE = { b: [[-33.4, 3.6, 29], [-34.2, 3.0, 25], [-41.2, -.2, 19], [-39.4, -.3, 12]], c: [[-38.6, 3.5, 18.4], [-37.4, 2.8, 16.6], [-31, -.2, 11], [-26.8, -.3, 10.4]], d: [[-38.6, 3.5, 26.6], [-37.4, 2.8, 28.4], [-31, -.2, 34], [-26.8, -.3, 33.6]], e: [[-33.8, 3.6, 55.4], [-34.6, 3.0, 53.4], [-38.6, -.2, 48], [-38.8, -.3, 40]] };
export async function eauPasse(S, k) { const p = VUE[k]; S.app.sfx('eau_file', .7); await film(S, null, 2.7, [[0, 2.7, p[0], p[1], p[2], p[3], 52]]); }
// ---------- la roue de la vanne douze, à deux
const TIENT = (a, d = 0) => ({ hips: [0, .80 - Math.abs(Math.sin(a)) * .05, .03], rot: [9 + d, 0, 0], chest: [10, Math.sin(a) * 9, 0], head: [-8, 0, 0], fL: [.20, .085, .10], fR: [-.20, .085, -.16], hL: [.26 + Math.sin(a) * .20, 1.22 + Math.cos(a) * .26, .50], hR: [-.26 + Math.sin(a) * .20, 1.22 - Math.cos(a) * .26, .50], gL: 1, gR: 1 });
export async function roue(J, S) {
  const W = S.W, app = S.app, w = W.vanne, z0 = w.z - 1.62; S.pose([w.x - .62, z0, 0]); const y = S.figure('ysee', w.x + .62, z0, 0, 0); S.figure('nour', w.x - 3.0, w.z - 3.6, .6); S.figure('enora', w.x - 4.2, w.z - 2.6, .7); S.figure('cassard', w.x + 3.6, w.z - 3.4, -.5); const h = S.h;
  await S.dit([S.plan([w.x - 3.2, 2.4, w.z - 5.6], [w.x, 2.0, w.z], 46, { p: [w.x - 2.0, 2.2, w.z - 4.8], l: [w.x, 1.9, w.z], t: 4 }), "ysee:calme|Il faut être deux. C'est écrit sur la notice. Mon père fait toujours écrire des notices.", "malo:sourire|Prête ?", "ysee:sourire|Je n'ai jamais rien ouvert de ma vie. ...Prête."]);
  const n = 9, F = Array.from({ length: n * 4 + 1 }, (_, i) => [i * .42, TIENT(i * PI / 2, i > 12 ? 4 : 0), 'io']); const gros = c => { c.play(keys(...F), { fin: .2, hold: 1 }); c.face('mal'); }; gros(h); gros(y); app.sfx('metal', .5); app.music(null); S.tremble = .4; let cr = 0, vu = 0;
  await film(S, null, 13.2, [
    [0, 3.4, [w.x - 1.9, 2.5, w.z + .4], [w.x - 1.5, 2.45, w.z + .1], [w.x, 1.75, z0], [w.x + .1, 1.85, z0], 48],
    [3.4, 2.8, [w.x + 1.0, 1.15, w.z - 3.7], [w.x + .7, 1.25, w.z - 3.3], [w.x, 1.8, w.z], [w.x, 2.0, w.z], 44],
    [6.2, 3.2, [w.x - 1.6, -.6, w.z - 9.4], [w.x - .6, .4, w.z - 13], [w.x, .4, w.z], [w.x, -.4, w.z - 3], 50],
    [9.4, 3.8, [w.x - 17, 9, w.z - 9], [w.x - 24, 13, w.z - 17], [w.x, 0, w.z - 6], [w.x - 6, -1, w.z - 22], 52]], (t, dt) => {
    const k = Math.min(1, t / 7.2); w.set(io(k)); if (t < 7 && (cr -= dt) < 0) { cr = .84; app.sfx('grince', .55, .9 + Math.random() * .2); } if (t > 4.4 && !vu) { vu = 1; app.sfx('grondement', .8); W.setEtier(-.32); S.tremble = 1; h.face('cri'); y.face('cri'); } if (t > 6.2 && vu === 1) { vu = 2; app.sfx('vague', .9); app.sfx('jaillit', .7); } if (t > 4.6) { S.tremble = Math.max(S.tremble || 0, .16); jet(S, w, t); app.cine.pt.update(dt); }
  });
  app.cine.pt.clear(); h.stop(.3); y.stop(.3); h.face('neutre'); y.face('neutre'); w.set(1); W.setEtier(-.32);
  await S.dit(["*|La mer passe. D'abord en tremblant, comme quelqu'un à qui on n'a pas ouvert depuis longtemps.", "ysee:choc|C'est nous qui avons fait ça ?", "malo:rire|C'est nous !", "ysee:calme|Mon père a construit ce mur pour qu'elle ne passe pas. Et elle a l'air... contente.", "cassard:calme|Mademoiselle Vauquelin. Sur le registre, à côté du nom de l'ouvrage, il y a une note de sa main. « Pour T. » Rien d'autre.", "ysee:triste|T. ...", "enora:choc|Venez. Venez vite. Elle va arriver aux bassins avant nous."]);
}
function jet(S, w, t) { const P = S.app.cine.pt; for (let i = 0; i < 5; i++) { const x = w.x + (Math.random() - .5) * 4, v = 2.5 + Math.random() * 4; P.emit({ p: new V(x, -.5 + Math.random() * .5, w.z - .5), v: new V((Math.random() - .5) * 2, 1 + Math.random() * 2.4, -v), g: 8, k: Math.random() < .4 ? 8 : 5, s: .16 + Math.random() * .3, s2: .5, l: .5 + Math.random() * .5, c: '#eaf6ff', c2: '#9cc4de', solid: 1, a: .75 }); } void t; }
// ---------- à l'aube, les œillets se remplissent un à un
export async function aube(J, S) {
  const W = S.W, app = S.app; W.vanne.set(1); W.setEtier(-.32); W.eauPartout(0, 1); W.debit = .42; app.music(null); S.pose([.2, 41, PI]); S.figure('enora', -1.0, 36.2, .3); S.figure('goulven', 1.0, 35.4, -.2); S.figure('zelie', 1.3, 38.6, PI + .3); S.figure('nour', -1.2, 39.4, PI - .3); S.figure('rozenn', .6, 43.4, PI);
  await S.dit([S.plan([3.6, 1.7, 45.4], [-1, .7, 36], 46, { p: [3.0, 1.5, 44.2], l: [-1, .8, 35], t: 5 }), "*|Cinq heures et quart. Personne ne parle. On écoute.", "zelie:calme|On n'entend rien.", "goulven:sourire|Justement. L'eau qui arrive, c'est d'abord les grenouilles qui se taisent."]);
  // d'est en ouest, du côté de l'étier vers la vasière, chaque bassin son tour
  const L = BASSINS.map((P, i) => [i, P.reduce((a, q) => a + q[0], 0) / 4, P.reduce((a, q) => a + q[1], 0) / P.length]).filter(q => q[0] < 30).sort((a, b) => (b[1] - a[1]) + (a[2] - b[2]) * .18), T0 = .8, DT = .40; let n = 0, m = 0;
  await film(S, null, 19.5, [
    [0, 4.6, [31, 1.0, 45], [26, 1.4, 41], [40, -.3, 33], [22, -.2, 33], 50],
    [4.6, 4.8, [15.5, 1.1, 50.6], [7, 1.7, 49.6], [12, -.2, 40], [2, -.2, 30], 54],
    [9.4, 5.0, [2, 5, 54], [-3, 15, 60], [0, 0, 34], [-4, -.5, 18], 54],
    [14.4, 5.1, [.9, 1.0, 45.6], [.5, 1.25, 47.0], [0, 1.0, 34], [0, 2.4, 24], 48]], (t) => {
    if (t > .2 && !m) { m = 1; app.music('aube'); app.sfx('eau_file', .7); } while (n < L.length && t > T0 + n * DT) { W.setEau({ [L[n][0]]: 1 }); if (n % 3 === 0) app.sfx('goutte', .4, .8 + n * .022); n++; } W.crepi.value = Math.min(1, Math.max(0, (t - 8) / 8));
  });
  W.eauPartout(1, 1); W.crepi.value = 1; W.debit = .09; W.trappes.a.set(1);
}
// ---------- au large, la forêt noire sort de l'eau
export function foret(J, S) {
  return async D => {
    const W = S.W, app = S.app; app.music('recul'); app.sfx('grondement'); S.tremble = 1; let k = 0; const y0 = W.sea.position.y;
    await film(S, D, 15, [
      [0, 4.6, [10, 2.0, 96], [6, 3.2, 104], [-10, 1.0, 190], [-16, 2.0, 200], 50],
      [4.6, 4.8, [-60, 5.0, 150], [-46, 8, 158], [-64, 4, 220], [-70, 6, 232], 54],
      [9.4, 5.6, [26, 16, 118], [14, 26, 104], [-30, 2, 210], [-44, 6, 240], 52]], t => { const u = Math.min(1, Math.max(0, (t - 1.2) / 11)); W.setForet(io(u)); W.sea.position.y = y0 - io(u) * .55; const q = t > 9.4 ? 3 : t > 4.6 ? 2 : 1; if (q !== k) { k = q; app.sfx(['', 'vague', 'racines', 'baleine'][q], .9, .8); S.tremble = .8; } if (t < 11) S.tremble = Math.max(S.tremble || 0, .18); });
    W.setForet(1);
  };
}
// ---------- le fest-noz : la chaîne tourne autour du puits, puis la caisse de 1986
const PAS = (() => { // la gavotte : petits pas de côté, bras croisés aux coudes
  const H = (y, r, f) => ({ hips: [0, .825 + y * .7, 0], rot: [0, 0, r], chest: [2, 0, -r * .5], head: [-3, 0, -r], ...f, hL: [.40, 1.06, .14], hR: [-.40, 1.06, .14], gL: .6, gR: .6 }); const a = H(-.05, 0, { fL: [.10, .085, .03], fR: [-.10, .085, .03] }), b = H(.05, 4, { fL: [.24, .22, .16], fR: [-.10, .085, .03] }), c = H(-.06, -2, { fL: [.24, .085, .05], fR: [-.08, .15, -.06] }), d = H(.03, -4, { fL: [.12, .085, .03], fR: [-.02, .26, .20] }); const L = [], B = .46; for (let i = 0; i < 44; i++) L.push([i * B, a, 'io'], [(i + .25) * B, b, 'io'], [(i + .5) * B, c, 'io'], [(i + .75) * B, d, 'io']); return L.map(([t, p, e]) => [t, p, e]); })(); void mirror;
export async function danse(J, S) {
  const W = S.W, app = S.app, C = [4, -26.5], R = 4.5; J.d.fl.foret = 1; W.setForet(1); S.pose([C[0] + 7.2, C[1] + 5.4, -2.3]); app.music('festnoz');
  const Q = ['zelie', 'enora', 'goulven', 'nour', 'lenaig', 'ewen', 'maiwenn', 'titouan', 'youna', 'nolwenn'].map(id => S.figure(id, C[0], C[1], 0)).filter(Boolean), son = ['oriane', 'hugo'].map((id, i) => S.figure(id, C[0] - 6.4 + i * 1.5, C[1] - 4.6 - i * .4, .8)); const tour = dt => { rot += dt * .20; Q.forEach((c, i) => { const a = rot + i / Q.length * PI * 2; c.root.position.set(C[0] + Math.sin(a) * R, W.ground(C[0] + Math.sin(a) * R, C[1] + Math.cos(a) * R, 3) ?? .8, C[1] + Math.cos(a) * R); c.root.rotation.y = a + PI; }); }; let rot = 0; tour(0); for (const c of Q) { c.play(keys(...PAS), { fin: .2, hold: 1 }); c.face('rire'); } for (const c of son) { c.play('wave', { fin: .2, upper: 1, rate: .6 }); c.face('sourire'); }
  await film(S, null, 13, [
    [0, 4.4, [C[0] + 9, 3.2, C[1] + 8], [C[0] + 5.6, 2.2, C[1] + 7.4], [C[0], 1.6, C[1]], [C[0], 1.7, C[1]], 50],
    [4.4, 4.2, [C[0], 1.75, C[1] + .4], [C[0], 1.75, C[1] - .4], [C[0] + 5, 1.75, C[1] + 1], [C[0] - 4, 1.8, C[1] - 4], 56],
    [8.6, 4.4, [C[0] - 8, 2.0, C[1] + 6], [C[0] - 12, 8, C[1] + 13], [C[0], 1.6, C[1]], [C[0] + 4, 2, C[1] - 6], 50]], (t, dt) => tour(dt));
  for (const c of [...Q, ...son]) { c.stop(.3); c.face('neutre'); }
  S.congedie(); await S.rafraichit(); S.pose([-20.4, -19.8, PI]); S.figure('ysee', -21.4, -21.4, .5, 0); S.figure('rozenn', -18.9, -21.6, -.5); const K = 'photo';
  await S.dit([S.plan([-15.4, 2.6, -16.8], [-20.2, 1.6, -21.4], 44, { p: [-16.6, 2.3, -17.8], l: [-20.2, 1.6, -21.4], t: 5 }), "*|À l'écart de la fête, sous l'auvent de la salorge, Ysée est assise sur une caisse en bois.", "malo:calme|C'est celle du maillot ?", "ysee:calme|Je l'ai prise dans le bureau de mon père. Il ne sait pas encore. Il y avait autre chose au fond. Sous le papier journal.", J.objet('Photo, été 1986', "Deux garçons sur un muret, devant la mer. Le grand porte un maillot blanc trop neuf, le numéro 12. Il tient le petit par la nuque. Le petit rit si fort qu'il est flou.", K), "rozenn:choc|...Tino.", "malo:choc|Vous le connaissez ?", "rozenn:triste|Tino Vauquelin. Numéro douze. Remplaçant. Il s'échauffait derrière le but quand l'eau est entrée.", "ysee:choc|Vauquelin ? C'est... c'est mon nom.", "rozenn:calme|Retourne la photo.", "*|Au dos, une écriture d'enfant : « Moi et Tino. Il a dit qu'il me mettrait un but. Armand, 9 ans. »", "ysee:triste|Mon père m'a toujours dit qu'il était fils unique.", "malo:calme|C'est pour ça, le mur.", "ysee:mal|Trente-sept kilomètres de mur. Et jamais un mot. Jamais.", "*|La bombarde s'arrête. Dans le silence, au large, le vent passe entre les troncs noirs. On dirait qu'il compte.", "ysee:calme|Kermeur. L'équipe jaune, c'est vrai qu'on y crie en mangeant des crêpes ?", "malo:sourire|C'est surtout Titouan.", "ysee:sourire|...Garde-moi une chaise. Je ne dis pas quand."]);
}
