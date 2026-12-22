// Règles chiffrées : éléments, duels, tirs, arrêts, niveaux, composition. Aucune dépendance au rendu.
import { PLAYERS, filler } from '../data/players.js'; import { TECHS } from '../data/techs.js';
const BAT = { vent: 'terre', terre: 'feu', feu: 'bois', bois: 'vent' };
export const elementMult = (a, b) => BAT[a] === b ? 1.25 : BAT[b] === a ? .8 : 1;
export const NIVMAX = 50, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// ---------- niveaux
export const xpFor = n => Math.round(60 + n * 22 + n * n * 3);
export function statsAt(id, niv = 1) { const p = PLAYERS[id], k = 1 + (niv - 1) * .03, o = {}; for (const s in p.ap) o[s] = p.ap[s] * k; return o; }
export const ptMax = (id, niv) => Math.round(42 + PLAYERS[id].ap.cran * .3 + niv * 2.4), peMax = (id, niv) => Math.round(70 + PLAYERS[id].ap.end * .5 + niv * 1.2);
export const techsOf = (p, niv, extra = []) => [...p.tech.filter(t => t[0] <= niv).map(t => t[1]), ...extra].filter((t, i, a) => TECHS[t] && a.indexOf(t) === i).map(t => TECHS[t]);
// techniques d'un joueur de l'histoire : le niveau le rend prêt, une scène les lui apprend (j.appris)
export const sues = (id, j) => (j.appris || []).filter(t => TECHS[t]).map(t => TECHS[t]), pretes = (id, j) => PLAYERS[id].tech.filter(([n, t]) => n <= j.niv && !(j.appris || []).includes(t)).map(t => t[1]);
export function gainXp(j, xp) { const techs = [], n0 = j.niv; j.xp += Math.max(0, xp | 0); while (j.niv < NIVMAX && j.xp >= xpFor(j.niv)) { j.xp -= xpFor(j.niv); j.niv++; for (const [n, t] of PLAYERS[j.id].tech) if (n === j.niv) techs.push(t); } if (j.niv >= NIVMAX) j.xp = 0; return { gain: j.niv - n0, niv: j.niv, techs }; }
// ---------- paliers d'une technique
const PAL = [0, 6, 16, 32, 55]; export const PALNOM = ['Morte-eau', 'Marée', 'Vive-eau', 'Équinoxe', 'Raz'];
export const palier = u => { let p = 1; for (let i = 1; i < 5; i++) if ((u || 0) >= PAL[i]) p = i + 1; return p; };
export const palierNext = u => { const p = palier(u); return p >= 5 ? null : { p: p + 1, k: ((u || 0) - PAL[p - 1]) / (PAL[p] - PAL[p - 1]), reste: PAL[p] - (u || 0) }; };
export const techPower = (t, el) => t.pui * (1 + .18 * ((t.lv || 1) - 1)) * (el && el === t.el ? 1.2 : 1);
// ---------- duel. c = { st, el, fat }. Choix simple ('dribble'|'force' contre 'tacle'|'contact') ou technique { …TECHS, lv }
export const BEATS = { dribble: 'tacle', tacle: 'force', force: 'contact', contact: 'dribble' };
const W = { dribble: s => s.dri * .7 + s.vit * .3, force: s => s.phy * .7 + s.dri * .3, tacle: s => s.def * .6 + s.vit * .4, contact: s => s.def * .6 + s.phy * .4 };
const isT = c => typeof c === 'object' && c;
export function sideScore(c, ch, other, role) { const f = c.fat ?? 1; if (isT(ch)) return ((role === 'att' ? c.st.dri * .75 + c.st.vit * .25 : c.st.def * .8 + c.st.phy * .2) + techPower(ch, c.el)) * f; return W[ch](c.st) * f * (!isT(other) && BEATS[ch] === other ? 1.35 : 1); }
export function duel(a, d, ca, cd, rnd = Math.random) { let x = sideScore(a, ca, cd, 'att'), y = sideScore(d, cd, ca, 'def'); const ea = isT(ca) ? ca.el : a.el, ed = isT(cd) ? cd.el : d.el, m = elementMult(ea, ed); if (m > 1) x *= m; else if (m < 1) y *= 1.25; x *= .92 + rnd() * .16; y *= .92 + rnd() * .16; return { win: x >= y, a: x, d: y, el: m }; }
// ---------- tir et arrêt
export const distK = d => clamp(1.10 - Math.max(0, d - 9) * .018, .40, 1.10);
export const shotPower = (s, t, d, rnd = Math.random) => (s.st.tir + (t ? techPower(t, s.el) : 0)) * (s.fat ?? 1) * distK(d) * (.87 + rnd() * .26);
// ce que le gardien peut arrêter à mains nues, tel que l'interface l'annonce
export const estime = g => (g.st.arr * 1.2 + 5) * (g.gants ?? 1);
export const savePower = (g, t, rnd = Math.random, how) => (estime(g) + (t ? techPower(t, g.el) * 1.1 : 0)) * (how === 'poings' ? 1.1 : 1) * (.91 + rnd() * .18);
export const blockPower = (d, t, rnd = Math.random) => (d.st.def * .36 + (t ? techPower(t, d.el) * .80 : 0)) * (d.fat ?? 1) * (.9 + rnd() * .2);
export const chainPower = (s, t, rnd = Math.random) => (s.st.tir * .22 + techPower(t, s.el) * .72) * (s.fat ?? 1) * (.93 + rnd() * .14);
// ---------- composition. pts : [poste, avancée 0..1, largeur -1..1]
export const FORMATIONS = {
  '4-4-2': { nom: 'Le Filet', pts: [['GB', 0, 0], ['DEF', .22, -.74], ['DEF', .17, -.26], ['DEF', .17, .26], ['DEF', .22, .74], ['MIL', .46, -.78], ['MIL', .40, -.24], ['MIL', .40, .24], ['MIL', .46, .78], ['ATT', .70, -.26], ['ATT', .70, .26]] },
  '4-3-3': { nom: 'Le Trident', pts: [['GB', 0, 0], ['DEF', .22, -.74], ['DEF', .17, -.26], ['DEF', .17, .26], ['DEF', .22, .74], ['MIL', .42, -.45], ['MIL', .37, 0], ['MIL', .42, .45], ['ATT', .68, -.68], ['ATT', .74, 0], ['ATT', .68, .68]] },
  '3-5-2': { nom: 'Le Grand Large', pts: [['GB', 0, 0], ['DEF', .18, -.48], ['DEF', .15, 0], ['DEF', .18, .48], ['MIL', .44, -.86], ['MIL', .38, -.34], ['MIL', .52, 0], ['MIL', .38, .34], ['MIL', .44, .86], ['ATT', .72, -.24], ['ATT', .72, .24]] },
  '3-4-3': { nom: "L'Étrave", pts: [['GB', 0, 0], ['DEF', .19, -.50], ['DEF', .15, 0], ['DEF', .19, .50], ['MIL', .44, -.72], ['MIL', .38, -.24], ['MIL', .38, .24], ['MIL', .44, .72], ['ATT', .69, -.55], ['ATT', .75, 0], ['ATT', .69, .55]] },
  '5v5': { nom: 'Le Losange', n: 5, pts: [['GB', 0, 0], ['DEF', .24, 0], ['MIL', .46, -.62], ['MIL', .46, .62], ['ATT', .70, 0]] },
};
export function completeLineup(L, roster, form = '4-4-2') { const F = (FORMATIONS[form] || FORMATIONS['4-4-2']).pts, own = new Set((roster || []).filter(i => PLAYERS[i])), used = new Set(), out = Array(F.length).fill(null); const want = (Array.isArray(L) ? L : []).map(i => own.has(i) ? i : null); const take = (k, i) => { if (i && !used.has(i)) { out[k] = i; used.add(i); return true; } }; const gb = [want[0], ...want, ...own].find(i => i && PLAYERS[i].pos === 'GB'); if (gb) take(0, gb); for (let k = 1; k < F.length; k++) take(k, want[k]); for (let k = 1; k < F.length; k++) if (!out[k]) { const free = [...own].filter(i => !used.has(i) && PLAYERS[i].pos !== 'GB'); take(k, free.find(i => PLAYERS[i].pos === F[k][0]) || free[0]); } let s = 700; for (let k = 0; k < F.length; k++) while (!out[k]) take(k, filler(s++, F[k][0], { boost: -8 })); return out; }
