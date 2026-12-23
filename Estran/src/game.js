// La partie : étapes de l'histoire, présence des gens, quêtes, recrutement, apprentissages, matchs. Le port et les menus l'interrogent.
import { el, wait, frame } from './app.js'; import { PLAYERS } from './data/players.js'; import { TECHS } from './data/techs.js'; import { TEAMS, teamSide } from './data/teams.js'; import { completeLineup, pretes } from './match/rules.js'; import { MatchScene } from './match/view.js'; import { PortScene } from './world/explore.js'; import { CH1, ETAPES } from './story/ch1.js'; import { GENS, OBJETS, BOUTEILLES } from './story/gens.js'; import { ECOLE, ECOLE_EL } from './story/ecole.js'; import { DEFIS } from './story/defis.js'; import { Ecran } from './ui/ecran.js'; import { apprentissage, epreuve } from './story/entrainement.js'; import { scripts } from './story/scripts.js'; import * as Vues from './story/vues.js'; import { LOIN } from './story/gens2.js'; import { ZONES, zoneOk } from './world/lieux.js';
const rang = e => ETAPES.indexOf(e); const OISEAUX = [['echasse', [-60.5, 15.2]], ['avocette', [-68, 20]], ['aigrette', [-50, 12]]];
export class Jeu {
  constructor(app, save) { this.app = app; this.s = save; app.save = save; app.jeu = this; this.sc = null; this.scene = 0; this.menu = 0; this.e = new Ecran(app, this); }
  get d() { return this.s.d; } get et() { return CH1[this.d.etape] || CH1.fin; }
  apres(e) { return rang(this.d.etape) >= rang(e); }
  // ---------- étapes
  async va(e, annonce) { this.d.etape = e; this.suivi = null; this.s.ecrit(); if (this.sc && !this.sc.mort) await this.sc.rafraichit(); if (annonce) this.annonce = 1; }
  // toute scène écrite passe par ici : l'interface se retire, puis revient
  async joue(f) { this.scene++; try { await f(); } catch (e) { console.error('scène', this.d.etape, e.stack || e); } finally { this.scene--; const S = this.sc; if (!this.scene && S && !S.mort) { S.congedie(); await S.rafraichit(); S.finScene(); this.s.ecrit(); if (this.annonce) { this.annonce = 0; S.hud.objectif(); } } } if (!this.scene) await this.arrive(this.sc); }
  async arrive(S) { if (!S || S.mort || this.scene) return; const e = this.d.etape, A = this.et.auto; if (A && !this.d.fl['a_' + e]) { await this.joue(async () => { await A(this, S); this.d.fl['a_' + e] = 1; }); } }
  // revenir se promener ; zone : dans quel lieu (par défaut, là où l'on était)
  async auPort(pos, zone) { if (zone && zone !== this.d.zone) { this.d.zone = zoneOk(zone); this.d.pos = null; } if (pos) this.d.pos = pos; await this.app.go(async a => { const s = this.sc = new PortScene(a, this); await s.load(k => this.e.charge(k)); return s; }, { charge: 1 }); return this.sc; }
  // ---------- qui est où
  nb() { return Object.keys(this.d.j).length; }
  get zone() { return this.d.zone || 'port'; }
  ici(o) { return (o?.z || 'port') === this.zone; }
  // la fiche d'une personne là où l'on est : chez elle, ou en voyage avec l'équipe
  g(id) { return LOIN[this.zone]?.[id] || GENS[id]; }
  invites() { return (this.et.z || 'port') === this.zone ? this.et.gens || [] : []; }
  present(id) { if (this.invites().includes(id)) return true; const v = LOIN[this.zone]?.[id]; if (v) return this.apres(v.si) && (id === 'rozenn' || !!this.d.j[id]); const g = GENS[id]; return this.ici(g) && this.vivant(id); }
  vivant(id) { const g = GENS[id]; return !!g && (!g.si || this.apres(g.si)) && !(id === 'octave' && !this.apres('fin')); }
  zoneDe(id) { return this.present(id) ? this.zone : GENS[id]?.z || 'port'; }
  // par où passer pour aller dans une autre zone
  sortie(z) { return ZONES[this.zone].sorties.find(s => s.vers === z && (!s.si || this.apres(s.si))); }
  ouvertes() { return Object.values(ZONES).filter(z => !z.ferme && (z.id === 'port' || this.d.fl['vu_' + z.id])); }
  // on arrive le matin, sauf si l'histoire a décidé de l'heure
  async voyage(z, pos, heure) { this.suivi = null; if (heure) this.d.heure = heure; else if (!['nuit', 'aube'].includes(this.d.etape)) this.d.heure = 'matin'; await this.auPort(pos || ZONES[z].arrive, z); }
  place(id) { const p = (this.et.z || 'port') === this.zone && this.et.place?.[id]; if (p) return p; if (id === 'lubin' && !this.d.j.lubin) { const n = this.d.fl.lubin || 0, q = GENS.lubin.fuit[Math.min(2, n)]; return [q[0], q[1], 9, 2.6]; } return null; }
  tenue(id) { return this.et.tenue?.[id] || (this.d.fl.maillot && this.d.j[id] ? 'bernicles' : null); }
  ou(id) { const g = GENS[id], q = this.quete(id); if (this.d.fl['s_' + id] && q && !q.ok) { if (g.si2.obj) return OBJETS[g.si2.obj].p; if (g.si2.oiseaux) { const o = OISEAUX.find(k => !this.d.fl['ois_' + k[0]]); if (o) return o[1]; } const t = g.si2.nb?.[0]; if (t && t !== 'livre') { const o = Object.keys(OBJETS).find(k => OBJETS[k].g === t && !this.d.tenus.includes(k)); if (o) return OBJETS[o].p; } if (t === 'livre') { const s = this.spots().find(s => s.id.startsWith('livre')); if (s) return s.p; } } const p = this.place(id) || this.g(id).p; return [p[0], p[1]]; }
  numero(id) { const n = PLAYERS[id]?.num; if (n) return n; const L = Object.keys(this.d.j).filter(i => !PLAYERS[i].num); return 12 + Math.max(0, L.indexOf(id)); }
  // ---------- quêtes : condition pour qu'une personne rejoigne l'équipe
  victoires() { return Object.values(this.d.battu).reduce((a, b) => a + b, 0); }
  quete(id) { const c = GENS[id]?.si2, d = this.d; if (!c) return null; const r = (a, b) => ({ ok: a >= b, a: Math.min(a, b), b }); if (c.defi) return { ...r(d.battu[c.defi] || 0, 1), defi: c.defi }; if (c.battu) return { ...r(d.battu[c.battu[0]] || 0, c.battu[1]), defi: c.battu[0] }; if (c.vict) return r(this.victoires(), c.vict); if (c.fait) return r(d.fl[c.fait] ? 1 : 0, 1); if (c.obj) return r(d.tenus.includes(c.obj) ? 1 : 0, 1); if (c.nb) return r(c.nb[0] === 'livre' ? d.fl.livre || 0 : d.tenus.filter(t => t.startsWith(c.nb[0])).length, c.nb[1]); if (c.bouts) return r(d.bouts.length, c.bouts); if (c.eq) return r(this.nb(), c.eq); if (c.oiseaux) return r(OISEAUX.filter(k => d.fl['ois_' + k[0]]).length, c.oiseaux); if (c.epreuve) return { ...r(d.fl['ep_' + c.epreuve] ? 1 : 0, 1), epreuve: c.epreuve }; return null; }
  objetVisible(id) { const o = OBJETS[id]; return !this.d.tenus.includes(id) && !!this.d.fl['s_' + o.q] && !this.d.j[o.q]; }
  bouteilleVisible(id) { const b = BOUTEILLES[id]; return !this.d.bouts.includes(id) && this.apres(b.si || 'recrues'); }
  pretes(id) { return this.d.j[id] && this.apres('recrues') ? pretes(id, this.d.j[id]) : []; }
  signe(id) { if (id.startsWith('ecole:')) return 'ecole'; const p = (this.et.z || 'port') === this.zone ? this.et.parle?.[id] : null; if (typeof p === 'function') return 'quete'; if (typeof p === 'string') return ''; if (this.d.j[id]) return id !== 'malo' && this.pretes(id).length ? 'ecole' : ''; if (!GENS[id]?.si2 || !this.apres('recrues')) return ''; if (GENS[id].renvoi || GENS[id].des && !this.apres(GENS[id].des)) return ''; return !this.d.fl['s_' + id] ? 'quete' : this.quete(id)?.ok ? 'quete' : ''; }
  // lieux où l'on peut agir
  spots() {
    const L = [], d = this.d, E = (this.et.z || 'port') === this.zone && this.et.spots?.(this); if (E) L.push(...E); for (const s of ZONES[this.zone].sorties) if (!s.si || this.apres(s.si)) L.push({ id: 'va:' + s.vers, p: s.p, v2: s.v2, signe: '' }); if (this.zone !== 'port') return this.spotsLoin(L); if (this.apres('recrues')) L.push({ id: 'tableau', p: [-35.9, -4.2], v2: 'Défis', signe: '' }); if (d.fl.s_basile && !d.j.basile) for (const [k, p] of [['suzon', [12.1, -3.2]], ['bar', [.4, -5]], ['nanou', [-6.2, -37.4]]]) if (!d.fl['livre_' + k]) L.push({ id: 'livre_' + k, p, v2: 'Livrer', signe: 'quete' });
    for (const t of this.pretes('malo')) { const e = ECOLE['malo.' + t]; if (e?.p) L.push({ id: 'ecole:' + t, p: e.p, v2: 'S’entraîner', signe: 'ecole' }); } if (this.d.etape === 'fonds' && !d.fl.vu_epave) L.push({ id: 'epave', p: [-4, 72], v2: 'Monter à bord', signe: 'quete' }); return L;
  }
  spotsLoin(L) { const T = { marais: [-21.4, -20.7] }[this.zone]; if (T && this.apres('sauniers')) L.push({ id: 'tableau', p: T, v2: 'Défis', signe: '' }); for (const t of this.pretes('malo')) { const e = ECOLE['malo.' + t]; if (e?.p && e.z === this.zone) L.push({ id: 'ecole:' + t, p: e.p, v2: 'S’entraîner', signe: 'ecole' }); } return L; }
  but() {
    const b = this.et.but; let o = typeof b === 'function' ? b(this) : b, z = this.et.z || 'port'; if (this.suivi && this.apres('recrues')) { const t = this.suivi; if (t.ecole) { const e = ECOLE['malo.' + t.ecole]; o = { t: `${PLAYERS[t.id].surnom} est au bord d’une technique`, p: t.id === 'malo' ? e?.p : this.ou(t.id) }; z = t.id === 'malo' ? e?.z || 'port' : this.zoneDe(t.id); } else if (!this.d.j[t.id]) { o = { t: `Recruter ${PLAYERS[t.id].surnom} (${this.nb()} joueurs)`, p: this.ou(t.id) }; z = this.zoneDe(t.id); } else this.suivi = null; }
    if (!o) return null; if (z !== this.zone && o.p) { const s = this.sortie(z); return { t: `${o.t} (${ZONES[z].nom})`, p: s?.p || null }; } return this.et.conseil && !this.suivi ? { ...o, t: `${o.t} · niveau ${this.et.conseil} conseillé` } : o;
  }
  nouveau() { return this.d.fl.neuf === 1 || this.s.pretes().length > 0 && this.apres('recrues'); }
  // ---------- parler
  async parle(id, S) { await this.joue(() => this._parle(id, S)); }
  async _parle(id, S) {
    const d = this.d, g = this.g(id), et = (this.et.z || 'port') === this.zone ? this.et : {}; let p = et.parle?.[id]; if (typeof p === 'string') { id = p; p = et.parle[id]; } if (typeof p === 'function') return p(this, S); const j = d.j[id]; if (j) { const t = this.pretes(id)[0]; if (t) return this.ecole(id, t, S); if (Array.isArray(p) && !d.fl['p_' + d.etape + id]) { d.fl['p_' + d.etape + id] = 1; return S.dit(p); } const L = g.jaune || [], n = d.fl['j_' + id] = ((d.fl['j_' + id] ?? -1) + 1) % L.length; return S.dit([L[n]]); }
    if (Array.isArray(p)) return S.dit(p); if (!g) return; if (!this.apres('recrues')) return S.dit(g.avant || g.attend || g.salut); if (g.des && !this.apres(g.des)) { const L = this.apres('aube') && g.avant2 || g.avant; if (L) await S.dit(L); return; } if (g.renvoi && !d.j[g.renvoi]) return this._parle(g.renvoi, S); if (id === 'rozenn') return S.dit(["rozenn:calme|89 minutes, 0" + d.chrono + ". J'ai tout mon temps. Enfin, il me reste cinquante-" + ['huit', 'neuf', 'huit', 'sept', 'six', 'cinq', 'quatre'][d.chrono] + " secondes."]); if (id === 'lubin') return this.lubin(S);
    if (!d.fl['s_' + id] && g.salut) { d.fl['s_' + id] = 1; this.suivi = { id }; await S.dit(g.salut, { cast: g.avec ? [id, 'malo', g.avec] : undefined }); await S.objets(); const q = this.quete(id); if (q?.defi) return this.defiDirect(id, q, S); if (q?.epreuve) return this.epreuve(id, S); if (!q?.ok) return; await S.pause(.3); }
    const q = this.quete(id); if (q && !q.ok) { if (!g.attend) return; await S.dit([...g.attend, ...(q.b > 1 ? [`*|${q.a} sur ${q.b}.`] : [])]); if (q.epreuve) return this.epreuve(id, S); if (q.defi) return this.defiDirect(id, q, S); return; }
    if (g.oui) { await S.dit(g.oui); await this.recrue(id, S); if (g.avec) await this.recrue(g.avec, S); }
  }
  async defiDirect(id, q, S) { if (!DEFIS.some(x => x[0] === q.defi && this.apres(x[1]))) return; if (await S.plusTard('Jouer maintenant', 'Plus tard')) return; const m = await this.defi(q.defi); await this.auPort(); if (m.won && this.quete(id).ok) { await this.sc.dit(GENS[id].oui); await this.recrue(id, this.sc); if (GENS[id].avec) await this.recrue(GENS[id].avec, this.sc); } }
  async epreuve(id, S) { if (await S.plusTard('Se mettre dans le but', 'Pas encore')) return; if (!await epreuve(S, id)) return S.dit(["idris:neutre|Trop tard. Reviens quand tu auras arrêté de cligner des yeux."]); this.d.fl['ep_' + id] = 1; await S.dit(GENS[id].oui); await this.recrue(id, S); }
  async lubin(S) { const d = this.d, g = GENS.lubin, n = d.fl.lubin; if (n == null) { S.figure('suzon', S.h.root.position.x + 2.4, S.h.root.position.z + 1.6, -2.2); await S.dit(g.salut); d.fl.lubin = 1; d.fl.s_lubin = 1; this.suivi = { id: 'lubin' }; await S.file('lubin'); return; } if (n < 2) { await S.dit(g.fuite[n - 1]); d.fl.lubin = n + 1; await S.file('lubin'); return; } if (n === 2 && !d.fl.lubin2) { d.fl.lubin2 = 1; } await S.dit(g.oui); await this.recrue('lubin', S); }
  async recrue(id, S) { if (!this.s.recrue(id, GENS[id].niv)) return; this.d.fl.neuf = 1; this.suivi = null; await this.e.vignette(id, { neuf: 1, n: this.nb() }); await S?.rafraichit(); this.s.ecrit(); }
  // ---------- ramasser, lire, livrer
  async ramasse(id, S, o) { await this.joue(async () => { const d = this.d, B = BOUTEILLES[id]; S.h.play('pitch', { fin: .1, fout: .2, upper: 1, rate: 1.6 }); this.app.sfx('ramasse'); if (B) { d.bouts.push(id); S.retire(o); await this.e.lettre(B, d.bouts.length); return; } const q = OBJETS[id]; d.tenus.push(id); S.retire(o); await this.e.objet(q.nom, q.txt, q.g || id); }); }
  async spot(id, S) { await this.joue(async () => {
    { const s = this.spots().find(q => q.id === id); if (s?.f) return s.f(this, S); } if (id.startsWith('va:')) { const z = id.slice(3), s = this.sortie(z); if (await S.plusTard(z === 'port' ? 'Rentrer à Port-Grève' : 'Partir pour ' + s.nom, 'Pas maintenant')) return; await this.voyage(z, s.a); return; } if (id === 'tableau') { const k = await this.e.page('defis'); if (k) { await this.defi(k); await this.auPort(); } return; } if (id.startsWith('ecole:')) return this.ecole('malo', id.slice(6), S);
    if (id.startsWith('livre_')) { const k = id.slice(6), d = this.d, T = { suzon: ["suzon:rire|Les huîtres de Basile ! À l'endroit, en plus. Tu iras loin."], bar: ["*|Un bras sort du Bar du Môle, prend la bourriche, et pose à la place une limonade."], nanou: ["*|La boulangerie sent le beurre salé. Une voix crie du fournil : « Pose-la sur le pétrin, mon petit ! »"] }; d.fl['livre_' + k] = 1; d.fl.livre = (d.fl.livre || 0) + 1; await S.dit([...T[k], `*|${d.fl.livre} sur 3.`]); return; }
    if (id === 'epave') { await S.dit([S.plan([-15, -2.5, 62], [-2, 1.5, 84], 52, { p: [-12, -1.5, 66], l: [-3, 3, 84], t: 5 }), "*|Sur la coque, on lit encore un nom : LA MORGANE. À l'intérieur, une cafetière. Elle est tiède.", "malo:choc|Tiède ?", "malo:calme|...Il y a quelqu'un, plus loin. Quelqu'un qui regarde le large."]); this.d.fl.vu_epave = 1; }
  }); }
  // ---------- super-techniques : la scène, le geste, la révélation
  async ecole(id, t, S) {
    const T = TECHS[t], e = ECOLE[id + '.' + t] || ECOLE_EL[T.el], L = k => e[k].map(l => l.replace(/^ID:/, id + ':')); if (id === 'malo') S.pose([S.h.root.position.x, S.h.root.position.z, S.h.root.rotation.y]); await S.dit(L('avant')); if (await S.plusTard('Essayer', 'Pas aujourd’hui')) return; const n = await apprentissage(S, id, t); if (!n) return; await this.demo(id, t, S, { neuf: 1 }); this.s.apprend(id, t); this.d.j[id].use[t] = n - 1; this.suivi = null; this.s.ecrit(); await this.e.technique(id, t, 1); await S.dit(L('apres'));
  }
  // la technique en grand, sur le terrain de la grève
  async demo(id, t, S, o = {}) { await Vues.demo(this, S, id, t, o); }
  // ---------- matchs
  equipe(form) { return completeLineup(form === '5v5' ? this.d.cinq : this.d.onze, Object.keys(this.d.j), form === '5v5' ? '5v5' : this.d.form); }
  async match(k, o = {}) {
    const T = TEAMS[k], five = T.form === '5v5', sans = Array.isArray(o.sans) ? o.sans : [o.sans, o.sans], bonus = o.revanche ? Math.min(6, this.d.battu[k] || 0) * 2 : 0; const h = this.d.heure; let fini; const p = new Promise(r => { fini = r; }); if (o.tuto) o.tutoriel = 1; this.sc = null;
    await this.app.go(async a => { const s = new MatchScene(a, { home: { ids: this.equipe(T.form), form: five ? '5v5' : this.d.form, save: Object.fromEntries(Object.entries(this.d.j)), niv: 1, sans: sans[0] }, away: teamSide(k, { sans: sans[1], niv: T.niv + bonus, pris: id => !!this.d.j[id] }), kits: ['bernicles', T.kit], noms: { 1: T.nom }, stade: T.stade, titre: o.titre || ZONES[this.zone].defi, cap: 'malo', mood: o.mood || T.mood, first: 0, or: o.or, fl: this.d.fl, maree: five ? null : [1, T.maree || 0], tuto: scripts.tuto(this, o) || (five ? null : scripts.maree(this)), script: o.script && scripts[o.script](this), auto: this.app.auto && this.app.auto !== 2, vite: this.app.auto && this.app.auto !== 2, rate: this.app.auto && this.app.auto !== 2 ? 6 : 1, onEnd: (r, homme, sc) => fini([r, homme, sc]) }); await s.load(v => this.e.charge(v)); return s; }, { charge: T });
    const [r, homme] = await p; this.d.heure = h; if (r.won) this.d.battu[k] = (this.d.battu[k] || 0) + 1; const b = this.s.bilan(r); this.s.ecrit(); await this.e.bilan(r, b, homme, T); return r;
  }
  async defi(k) { return this.match(k, { titre: this.d.battu[k] ? 'La revanche' : ZONES[this.zone].defi, revanche: 1 }); }
  async ouvre(p) { if (this.menu || this.scene) return; this.menu = 1; this.sc?.hud.show(false); if (p === 'equipe') this.d.fl.neuf = 0; let v; try { v = await this.e.page(p); } finally { this.menu = 0; this.sc?.hud.show(true); this.sc?.hud.but(); this.s.ecrit(); } if (v?.va) { if (v.ici) { this.sc.garde(); this.d.heure = v.h; await this.auPort(); } else await this.voyage(v.va, null, v.h); } }
  // ---------- moments (à glisser dans un dialogue)
  avis(...a) { return () => this.e.avis(...a); } chrono(a, b) { return () => this.e.chrono(a, b); } objet(n, t, i) { return () => this.e.objet(n, t, i); }
  moteur() { return async D => { this.app.sfx('moteur'); this.app.stage.fx.vig = .4; D.sc.tremble = .8; await D.attend(1.6); }; }
  cloche() { return async D => { for (let i = 0; i < 3; i++) { this.app.sfx('cloche', 1 - i * .15); D.sc.tremble = .25; await D.attend(1.5); } }; }
  recul(k, t) { return D => Vues.recul(this, D, k, t); }
  prologue() { return Vues.prologue(this); }
  aide(k) { this.aider = k; return this.e.aide(k); }
}
export { frame, wait, el };
