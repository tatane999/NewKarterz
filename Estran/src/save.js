// La sauvegarde : un seul objet, dans le navigateur, avec une copie de secours. Tout ce qui est abîmé ou absent est réparé.
import { PLAYERS } from './data/players.js'; import { zoneOk } from './world/lieux.js'; import { FORMATIONS, gainXp, pretes, palier, NIVMAX } from './match/rules.js';
const K = 'estran.partie', K2 = K + '.secours'; const obj = x => x && typeof x === 'object' && !Array.isArray(x) ? x : {}, num = (x, d, a = -1e9, b = 1e9) => Number.isFinite(x) ? Math.max(a, Math.min(b, x)) : d;
export const DEPART = ['zelie', 'gwendal', 'nour', 'malo', 'youna'];
export const fiche = (niv = 1) => ({ niv, xp: 0, use: {}, appris: [] });
export function neuve() { const s = { v: 1, etape: 'prologue', fl: {}, j: {}, form: '4-4-2', onze: [], cinq: [...DEPART], tenus: [], bouts: [], vus: [], vict: {}, battu: {}, pos: null, zone: 'port', maree: 0, chrono: 0, heure: 'matin', temps: 0, opt: { mus: 1, bruit: 1, amb: 1 } }; for (const id of DEPART) s.j[id] = fiche(1); return s; }
export function repare(x) {
  const n = neuve(), s = obj(x); if (s.v !== 1) return null; const o = { ...n, ...s, fl: obj(s.fl), vict: obj(s.vict), battu: obj(s.battu), opt: { ...n.opt, ...obj(s.opt) }, j: {} }; for (const k of ['onze', 'cinq', 'tenus', 'bouts', 'vus']) o[k] = Array.isArray(s[k]) ? s[k].map(v => typeof v === 'string' ? v : '').filter((v, i, a) => v || k === 'onze' || k === 'cinq') : n[k]; for (const [id, q] of Object.entries(obj(s.j))) if (PLAYERS[id] && !PLAYERS[id].filler && !PLAYERS[id].pnj) { const f = obj(q); o.j[id] = { niv: num(Math.round(f.niv), 1, 1, NIVMAX), xp: num(f.xp, 0, 0), use: Object.fromEntries(Object.entries(obj(f.use)).filter(e => Number.isFinite(e[1]))), appris: Array.isArray(f.appris) ? [...new Set(f.appris)] : [] }; } for (const id of DEPART) o.j[id] ||= fiche(1);
  o.form = FORMATIONS[s.form] && s.form !== '5v5' ? s.form : '4-4-2'; o.temps = num(s.temps, 0, 0); o.maree = num(s.maree, 0, 0, 1); o.chrono = num(s.chrono, 0, 0); o.pos = Array.isArray(s.pos) && s.pos.length === 4 && s.pos.every(Number.isFinite) ? s.pos : null; { const z = zoneOk(s.zone); if (z !== s.zone && s.zone != null) o.pos = null; o.zone = z; } if (typeof o.etape !== 'string') o.etape = 'prologue'; /* chapitre 1 terminé avant que la suite existe : la suite commence */ if (o.etape === 'fin' && o.fl.fin1) o.etape = 'route'; const pl = (L, n) => L.slice(0, n).map((id, i, a) => o.j[id] && a.indexOf(id) === i ? id : ''); o.onze = pl(o.onze, 11); o.cinq = pl(o.cinq, 5); if (!o.onze.some(Boolean)) o.onze = []; return o;
}
export class Save {
  constructor(store) { this.st = store || (() => { try { const s = globalThis.localStorage; s.setItem('estran.essai', '1'); s.removeItem('estran.essai'); return s; } catch { return null; } })(); this.d = null; this.ok = !!this.st; }
  lit() { for (const k of [K, K2]) { try { const t = this.st?.getItem(k); if (!t) continue; const s = repare(JSON.parse(t)); if (s) return this.d = s; } catch { /* sauvegarde illisible : on essaie la copie */ } } return null; }
  existe() { return !!this.lit(); }
  neuve() { return this.d = neuve(); }
  ecrit() { if (!this.d || !this.st) return false; try { const old = this.st.getItem(K); if (old) this.st.setItem(K2, old); this.st.setItem(K, JSON.stringify(this.d)); return true; } catch { return this.ok = false; } }
  flush() { this.ecrit(); }
  // ---------- l'équipe
  recrue(id, niv) { const d = this.d; if (d.j[id]) return false; d.j[id] = fiche(Math.max(1, Math.min(NIVMAX, niv || Math.max(1, this.moyenne() - 1)))); return true; }
  moyenne() { const L = Object.values(this.d.j).map(q => q.niv).sort((a, b) => b - a).slice(0, 11); return Math.round(L.reduce((a, b) => a + b, 0) / Math.max(1, L.length)); }
  apprend(id, t) { const j = this.d.j[id]; if (!j || j.appris.includes(t)) return false; j.appris.push(t); return true; }
  pretes() { return Object.keys(this.d.j).flatMap(id => pretes(id, this.d.j[id]).map(t => [id, t])); }
  // après un match : expérience, usage des techniques. Renvoie de quoi raconter les progrès
  bilan(r) { const out = [], d = this.d; for (const id in d.j) { const j = d.j[id], joue = id in r.perso, a = { niv: j.niv, xp: j.xp }, xp = Math.round(joue ? r.xp + (r.perso[id] || 0) : r.xp * .6), pal = []; for (const [t, n] of Object.entries(r.use[id] || {})) { const p0 = palier(j.use[t]); j.use[t] = (j.use[t] || 0) + n; const p1 = palier(j.use[t]); if (p1 > p0) pal.push([t, p1]); } const g = gainXp(Object.defineProperty(j, 'id', { value: id, enumerable: false, configurable: true }), xp); out.push({ id, joue, xp, avant: a, niv: j.niv, gain: g.gain, pret: g.techs.filter(t => !j.appris.includes(t)), pal }); } return out.sort((a, b) => b.joue - a.joue || b.gain - a.gain || b.xp - a.xp); }
}
