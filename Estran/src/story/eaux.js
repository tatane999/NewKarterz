// L'eau du marais selon la partie : bassins secs, chemin de l'eau de Goulven, puis les œillets pleins.
import { COBIER, VASIERE } from '../world/marais.js';
// le chemin de l'eau : b vasière→cobier, c et d cobier→œillets, e la bonde qui vide tout. À trouver : b et c levées, d et e baissées.
export const TRAPPES = { b: { p: [-43, 20], q: [-43.2, 21.4], nom: 'la vasière' }, c: { p: [-34, 11], q: [-34, 12.4], nom: 'l’œillet du haut' }, d: { p: [-34, 34], q: [-34, 32.6], nom: 'l’œillet du bas' }, e: { p: [-38.4, 50.6], q: [-37, 50.6], nom: 'la bonde' } };
export const HAUT = 6, BAS = 18; // les deux œillets du casse-tête
export const DEPART = { b: 0, c: 0, d: 1, e: 1 };
export const levee = (d, k) => !!(d.fl['tr_' + k] ?? DEPART[k]);
export function niveaux(d) { const [b, c, k, e] = ['b', 'c', 'd', 'e'].map(q => levee(d, q)), co = b ? (e ? .22 : k ? .55 : .95) : 0; return { [VASIERE]: b && e ? .62 : .8, [COBIER]: co, [HAUT]: c && co > .9 ? 1 : 0, [BAS]: k && co > .4 ? .42 : 0 }; }
export const reussi = d => niveaux(d)[HAUT] === 1;
// ce que l'eau raconte quand on se trompe
export const verdict = d => { const L = k => levee(d, k); return !L('b') ? 'sec' : L('e') ? 'bonde' : L('d') ? 'bas' : !L('c') ? 'attend' : 'ok'; };
const plein = (J, d) => J?.apres ? J.apres('sauniers') || d.etape === 'aube' && d.fl.eau : false;
export function poseMarais(W, J, d) {
  W.dejaPose = 1; for (const k in TRAPPES) W.trappes[k].set(levee(d, k), 1); W.trappes.a.set(plein(J, d), 1);
  if (plein(J, d)) { W.eauPartout(1, 1); W.crepi.value = 1; W.setEtier(-.32); W.et.position.y = -.32; W.poseTas(i => d.etape === 'sauniers' ? .55 + (i % 5) * .08 : .85 + (i % 4) * .1); W.vanne.set(1); }
  else { W.eauPartout(0, 1); W.setEau(J?.apres?.('trappes') ? niveaux(d) : { [VASIERE]: .8 }, 1); W.crepi.value = 0; W.setEtier(-1.5); W.et.position.y = -1.5; W.poseTas(0); W.vanne.set(0); }
  W.setForet(J?.apres?.('fin2') || d.etape === 'festnoz' && d.fl.foret ? 1 : 0);
}
