// Ce que chacun ressent, à sa façon. Une situation s'écrit '!duel', '!gagne'… et donne une expression différente selon le caractère :
// l'ardent s'emporte, le joueur s'amuse, le froid ne montre presque rien, le doux prend tout à cœur.
const T = {
  ardent: { perce: 'hurle', duel: 'fache', nargue: 'defi', elan: 'concentre', frappe: 'hurle', gagne: 'fier', perdu: 'fache', but: 'hurle', fete: 'rire', encaisse: 'fache', arret: 'hurle', bravo: 'joie', salue: 'defi', bouscule: 'fache', repos: 'neutre', course: 'course', attente: 'concentre', mene: 'fier', court: 'fache', fin: 'epuise' },
  joueur: { perce: 'cri', duel: 'defi', nargue: 'amuse', elan: 'defi', frappe: 'cri', gagne: 'amuse', perdu: 'gene', but: 'joie', fete: 'rire', encaisse: 'choc', arret: 'rire', bravo: 'rire', salue: 'joie', bouscule: 'surpris', repos: 'sourire', course: 'entrain', attente: 'curieux', mene: 'amuse', court: 'concentre', fin: 'epuise' },
  froid: { perce: 'effort', duel: 'froid', nargue: 'froid', elan: 'concentre', frappe: 'effort', gagne: 'fier', perdu: 'doute', but: 'fier', fete: 'sourire', encaisse: 'doute', arret: 'fier', bravo: 'fier', salue: 'calme', bouscule: 'doute', repos: 'calme', course: 'concentre', attente: 'calme', mene: 'calme', court: 'concentre', fin: 'epuise' },
  doux: { perce: 'effort', duel: 'concentre', nargue: 'doute', elan: 'concentre', frappe: 'cri', gagne: 'joie', perdu: 'triste', but: 'joie', fete: 'joie', encaisse: 'triste', arret: 'joie', bravo: 'joie', salue: 'sourire', bouscule: 'gene', repos: 'doux', course: 'entrain', attente: 'curieux', mene: 'sourire', court: 'pensif', fin: 'epuise' },
};
const QUI = { malo: 'joueur', zelie: 'joueur', idris: 'ardent', nour: 'froid', soizic: 'froid', titouan: 'doux', basile: 'doux', gwendal: 'ardent', come: 'doux', youna: 'joueur', lubin: 'joueur', anais: 'ardent', karim: 'doux', erwan: 'froid', maud: 'froid', felix: 'joueur', awa: 'joueur', jos: 'doux', mei: 'froid', hugo: 'froid', rose: 'ardent', tugdual: 'joueur', corentin: 'doux', sami: 'doux', paol: 'doux', ines: 'ardent', suzon: 'doux', vraquier: 'froid', octave: 'froid', bertille: 'ardent', marius: 'joueur', riton: 'ardent', rivet: 'ardent', bleuenn: 'joueur', rozenn: 'doux', yvon: 'joueur', ysee: 'froid' }, EL = { feu: 'ardent', vent: 'joueur', terre: 'doux', bois: 'doux' };
export const caractere = d => d.car || QUI[d.id] || EL[d.el] || 'doux';
/** '!situation' -> nom d'expression ; un nom ordinaire passe tel quel. */
export const ressent = (d, e) => e[0] === '!' ? T[caractere(d)][e.slice(1)] || 'neutre' : e;
// Ceux qui écoutent réagissent à ce qu'ils voient sur le visage de qui parle.
const R = {
  rire: { ardent: 'amuse', joueur: 'rire', froid: 'calme', doux: 'sourire' }, joie: { ardent: 'sourire', joueur: 'joie', froid: 'calme', doux: 'joie' }, sourire: { ardent: 'calme', joueur: 'sourire', froid: 'calme', doux: 'sourire' }, doux: { ardent: 'calme', joueur: 'doux', froid: 'calme', doux: 'doux' }, amuse: { ardent: 'doute', joueur: 'amuse', froid: 'doute', doux: 'sourire' },
  fache: { ardent: 'fache', joueur: 'surpris', froid: 'froid', doux: 'gene' }, cri: { ardent: 'fache', joueur: 'choc', froid: 'doute', doux: 'choc' }, defi: { ardent: 'defi', joueur: 'defi', froid: 'froid', doux: 'doute' }, froid: { ardent: 'fache', joueur: 'doute', froid: 'froid', doux: 'gene' }, fier: { ardent: 'defi', joueur: 'amuse', froid: 'doute', doux: 'sourire' },
  triste: { ardent: 'pensif', joueur: 'triste', froid: 'pensif', doux: 'triste' }, mal: { ardent: 'surpris', joueur: 'gene', froid: 'pensif', doux: 'triste' }, gene: { ardent: 'doute', joueur: 'amuse', froid: 'calme', doux: 'doux' }, choc: { ardent: 'surpris', joueur: 'surpris', froid: 'curieux', doux: 'surpris' }, surpris: { ardent: 'curieux', joueur: 'amuse', froid: 'curieux', doux: 'curieux' }, doute: { ardent: 'curieux', joueur: 'curieux', froid: 'pensif', doux: 'curieux' },
};
export const reaction = (d, e) => R[e]?.[caractere(d)] || null;
/** Une réplique sans expression indiquée prend celle de sa ponctuation. */
export const ton = txt => /[?]\s*»?$/.test(txt) ? 'curieux' : /!\s*»?$/.test(txt) ? 'anime' : /…\s*»?$/.test(txt) ? 'pensif' : 'neutre';
