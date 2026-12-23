// Tenues et équipes. a = fond, b = motif, c = revers/col, s = short, k = bas, k2 = liseré, n = numéro.
export const KITS = {
  bernicles: { id: 'ber', nom: 'Les Bernicles', a: '#ffc81f', b: '#1d3266', b2: '#ffd755', sl: '#1d3266', c: '#ffffff', s: '#1d3266', k: '#ffc81f', k2: '#1d3266', n: '#ffffff', no: '#1d3266', motif: 'coquille', crest: 'bernicle', ca: '#ffc81f', cb: '#1d3266', band: '#e8412c' },
  berniclesG: { id: 'berG', a: '#1f8f86', b: '#127067', c: '#f4efe0', s: '#0f4b48', k: '#1f8f86', k2: '#f4efe0', n: '#ffffff', no: '#0f4b48', g: '#f5c518', motif: 'gardien', crest: 'bernicle', ca: '#f5c518', cb: '#0f4b48', long: 1 },
  legende: { id: 'leg', nom: "Sélection de l'Estran 1986", a: '#f6f1e2', b: '#1d2d55', c: '#c6262e', s: '#1d2d55', k: '#f6f1e2', k2: '#c6262e', n: '#c6262e', no: '#f6f1e2', motif: 'mariniere', crest: 'ancre', ca: '#c6262e' },
  legendeG: { id: 'legG', a: '#c6262e', b: '#8f1820', c: '#f6f1e2', s: '#1d2d55', k: '#c6262e', k2: '#f6f1e2', n: '#fff', g: '#f6f1e2', motif: 'gardien', long: 1 },
  digues: { id: 'dig', nom: 'Digue Olympique', a: '#e9edf2', b: '#cfd6df', c: '#ff6a3a', s: '#27324a', k: '#27324a', k2: '#ff6a3a', n: '#27324a', no: '#e9edf2', motif: 'briques', crest: 'digue', ca: '#ff6a3a', cb: '#ffffff', sponsor: 'COMPAGNIE|DES DIGUES', ss: 10, band: '#ff6a3a' },
  diguesG: { id: 'digG', a: '#ff6a3a', b: '#d94f22', c: '#27324a', s: '#27324a', k: '#ff6a3a', k2: '#27324a', n: '#fff', no: '#27324a', g: '#27324a', motif: 'gardien', crest: 'digue', ca: '#fff', cb: '#27324a', long: 1 },
  goelands: { id: 'goe', nom: 'Goélands de la Criée', a: '#ffffff', b: '#7fb4d6', c: '#3d6f9b', s: '#3d6f9b', k: '#ffffff', k2: '#3d6f9b', n: '#e8412c', no: '#ffffff', motif: 'vagues', crest: 'goeland', ca: '#3d6f9b' },
  goelandsG: { id: 'goeG', a: '#3a3f58', b: '#565d80', c: '#fff', s: '#222538', k: '#3a3f58', k2: '#fff', n: '#fff', g: '#e8412c', motif: 'gardien', long: 1 },
  crabes: { id: 'cra', nom: 'Les Crabes du Quai', a: '#d9442e', b: '#8f2015', c: '#ffe3b0', s: '#40201a', k: '#d9442e', k2: '#ffe3b0', n: '#ffe3b0', no: '#8f2015', motif: 'ecailles', crest: 'crabe', ca: '#ffe3b0' },
  crabesG: { id: 'craG', a: '#40201a', b: '#6b3529', c: '#ffe3b0', s: '#40201a', k: '#40201a', k2: '#ffe3b0', n: '#ffe3b0', g: '#ffe3b0', motif: 'gardien', long: 1 },
  chantier: { id: 'cha', nom: 'Rouille & Cie', a: '#2f6f5e', b: '#f08a2c', c: '#f08a2c', s: '#1d3d35', k: '#2f6f5e', k2: '#f08a2c', n: '#fff', no: '#1d3d35', motif: 'echarpe', crest: 'ancre', ca: '#fff' },
  chantierG: { id: 'chaG', a: '#f08a2c', b: '#c46a18', c: '#1d3d35', s: '#1d3d35', k: '#f08a2c', k2: '#1d3d35', n: '#fff', g: '#1d3d35', motif: 'gardien', long: 1 },
  epave: { id: 'epa', nom: "L'Équipage de l'Épave", a: '#6d8f98', b: '#3c5a63', c: '#cfe6ea', s: '#2c4249', k: '#6d8f98', k2: '#cfe6ea', n: '#eafcff', no: '#2c4249', motif: 'chevron', crest: 'vague', ca: '#eafcff' },
  epaveG: { id: 'epaG', a: '#2c4249', b: '#456370', c: '#cfe6ea', s: '#1d2d33', k: '#2c4249', k2: '#cfe6ea', n: '#eafcff', g: '#cfe6ea', motif: 'gardien', long: 1 },
  // ---------- Kerhalen
  sauniers: { id: 'sau', nom: 'Les Sauniers', a: '#fdfbf6', b: '#f3c9cf', c: '#c2415a', s: '#5b6b7a', k: '#fdfbf6', k2: '#c2415a', n: '#c2415a', no: '#fdfbf6', motif: 'oeillets', crest: 'sel', ca: '#c2415a', cb: '#fdfbf6' },
  sauniersG: { id: 'sauG', a: '#c2415a', b: '#a02f48', c: '#fdfbf6', s: '#5b6b7a', k: '#c2415a', k2: '#fdfbf6', n: '#fdfbf6', no: '#7a2036', g: '#fdfbf6', motif: 'gardien', crest: 'sel', ca: '#fdfbf6', cb: '#c2415a', long: 1 },
  nuit: { id: 'nui', nom: "L'Équipe de Nuit", a: '#27324a', b: '#1b2238', c: '#ff6a3a', s: '#1b2238', k: '#27324a', k2: '#ff6a3a', n: '#ffd98a', no: '#1b2238', motif: 'bloc', crest: 'lune', ca: '#ffd98a', cb: '#27324a', band: '#ff6a3a' },
  nuitG: { id: 'nuiG', a: '#ff6a3a', b: '#d94f22', c: '#1b2238', s: '#1b2238', k: '#ff6a3a', k2: '#1b2238', n: '#1b2238', no: '#ff6a3a', g: '#ffd98a', motif: 'gardien', crest: 'lune', ca: '#1b2238', cb: '#ff6a3a', long: 1 },
};
// Équipes adverses. ids : joueurs nommés à leur poste (le reste est complété), tech : répertoire des anonymes par poste (éveillé au niveau 4).
import { filler, PLAYERS } from './players.js'; const POS = { '4-4-2': 'GB DEF DEF DEF DEF MIL MIL MIL MIL ATT ATT', '4-3-3': 'GB DEF DEF DEF DEF MIL MIL MIL ATT ATT ATT', '3-5-2': 'GB DEF DEF DEF MIL MIL MIL MIL MIL ATT ATT', '3-4-3': 'GB DEF DEF DEF MIL MIL MIL MIL ATT ATT ATT', '5v5': 'GB DEF MIL MIL ATT' };
export const TEAMS = {
  crabes: { f: .98, fa: 1.36, kit: 'crabes', form: '5v5', niv: 2, iq: .3, seed: 40, noms: { 1: 'riton' }, el: ['feu', 'bois'], tech: { ATT: ['harpon'], GB: ['chalut'] }, stade: 'greve', cap: 'riton', mot: 'Dockers du quai Nord. Ça pousse.' },
  chantier: { f: 1.2, fa: 1.12, kit: 'chantier', form: '5v5', niv: 5, iq: .4, seed: 60, noms: { 2: 'rivet' }, el: ['terre', 'feu'], tech: { ATT: ['forge'], DEF: ['ardoise'], GB: ['dolmen'] }, stade: 'greve', cap: 'rivet', mot: 'Le chantier de démolition. Solides, rouillés, têtus.' },
  goelands: { f: .90, fa: .98, kit: 'goelands', form: '4-3-3', niv: 6, iq: .5, seed: 80, noms: { 9: 'bleuenn' }, el: ['vent', 'vent', 'bois'], tech: { ATT: ['rafale', 'goeland'], MIL: ['brume', 'algues'], DEF: ['casier', 'ardoise'], GB: ['chalut'] }, stade: 'criee', cap: 'bleuenn', mot: "L'équipe de la criée. Rapides, bruyants, partout." },
  epave: { kit: 'epave', form: '3-5-2', niv: 17, iq: .8, seed: 120, noms: { 9: 'vraquier' }, el: ['vent', 'terre'], tech: { ATT: ['rafale', 'baleine'], MIL: ['brume', 'phare', 'menhir'], DEF: ['goemon', 'ardoise'], GB: ['chalut'] }, stade: 'greve', cap: 'vraquier', mot: "Personne ne les a vus arriver." },
  digues: { f: .80, maree: 1, kit: 'digues', form: '3-4-3', niv: 9, iq: .72, seed: 160, noms: { 2: 'octave', 9: 'ysee' }, el: ['terre', 'terre', 'feu'], tech: { ATT: ['forge', 'briselames'], MIL: ['menhir', 'feufollet'], DEF: ['vanne', 'ardoise'], GB: ['dolmen'] }, stade: 'digues', cap: 'ysee', mot: 'La Compagnie joue comme elle construit : droit, haut, cher.' },
  sauniers: { f: .84, fa: 1, maree: 1, kit: 'sauniers', form: '4-4-2', niv: 13, iq: .74, seed: 400, noms: { 2: 'goulven', 3: 'maiwenn', 6: 'enora', 7: 'ewen' }, el: ['terre', 'bois', 'vent', 'terre'], tech: { ATT: ['sel', 'echasse'], MIL: ['miroir', 'algues'], DEF: ['mulon', 'ardoise'], GB: ['gabelle'] }, stade: 'saline', cap: 'enora', mot: 'Ils ont neuf cents ans de patience. Ils te laissent venir.' },
  nuit5: { f: .92, fa: 1, kit: 'nuit', form: '5v5', niv: 11, iq: .66, seed: 430, noms: { 1: 'cassard' }, el: ['vent', 'terre', 'feu'], tech: { ATT: ['rafale'], MIL: ['brume', 'feufollet'], DEF: ['vanne'], GB: ['dolmen'] }, stade: 'saline', mood: 'nuit', cap: 'cassard', mot: 'Cinq gardiens, zéro but à garder. Ce soir, ils en ont un.' },
  legende: { kit: 'legende', form: '4-4-2', niv: 20, iq: .8, seed: 200, noms: { 9: 'yvon' }, el: ['vent'], tech: { ATT: ['goeland'], MIL: ['brume'], DEF: ['casier'], GB: ['dolmen'] }, stade: 'legende', cap: 'yvon', mot: '' },
};
for (const k in TEAMS) TEAMS[k].id = k;
// pris : une personne passée chez nous ne joue plus contre nous
export function teamIds(k, pris) { const t = TEAMS[k]; return POS[t.form].split(' ').map((p, i) => t.noms[i] && !pris?.(t.noms[i]) ? t.noms[i] : filler(t.seed + i, p, { el: t.el[i % t.el.length], acc: KITS[t.kit].c, tech: (T => T ? [[4, T[i % T.length]]] : [])(t.tech[p]), boost: (i * 7) % 5 - 2 })); }
export const teamSide = (k, o = {}) => { const t = TEAMS[k]; return { ids: teamIds(k, o.pris), form: t.form, niv: o.niv || t.niv, iq: t.iq, boost: t.f, fa: t.fa, key: k, cap: o.pris?.(t.cap) ? null : t.cap, ...o }; };
export { PLAYERS };
