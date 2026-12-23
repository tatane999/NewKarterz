// Les lieux de la région : noms, passages, musique, heures. Sans image, pour que la sauvegarde et les tests puissent les lire.
export const ZONES = {
  port: { nom: 'Port-Grève', defi: 'Défi du port', arrive: [-31, 0, 2, 0], mots: ['Marée haute, vent de sud-ouest', 'Les gaufres sont chaudes', 'Trois goélands, un hareng', 'Basile est bientôt prêt', 'La peinture est encore fraîche'],
    // passages : où l'on quitte le lieu, vers où, et où l'on arrive
    sorties: [{ vers: 'marais', p: [-40.6, 160], si: 'route', nom: 'Kerhalen', v2: 'Prendre la route', a: [6, 0, 108, Math.PI] }], musique: d => d.heure === 'soir' || d.etape === 'soir' ? 'soir' : 'port', amb: 'mer', pas: H => H.x < -46 || H.z > 13 && H.y < -3 ? 'pas_sable' : H.z > 13 && H.y < -.3 ? 'pas_bois' : 'pas',
    titre: d => d?.maree > .5 ? [[34, 5, 62], [14, -1, 20]] : [[-30, 2.4, 30], [6, 5.5, -30]], heure: d => d?.fl?.fin1 ? 'soir' : d?.heure || 'aube', carte: [58, 60], sous: 'Le port, ses fonds découverts, le môle' },
  marais: { nom: 'Kerhalen', defi: 'Défi des marais', arrive: [6, 0, 108, Math.PI], mots: ['Vent de nord-est, bon pour le sel', 'Les échasses sont rentrées', 'Le chaume sèche', 'Goulven dit que ça va venir', 'On marche au milieu du talus, pas au bord'],
    sorties: [{ vers: 'port', p: [8, 113], nom: 'Port-Grève', v2: 'Rentrer au port', a: [-40.8, 0, 156, Math.PI] }], musique: d => d.heure === 'nuit' ? null : d.etape === 'festnoz' ? 'festnoz' : 'marais', amb: 'marais_fond', pas: (H, W) => W.mouille(H.x, H.z) ? 'pas_eau' : H.y > .3 && H.z > -15.4 ? 'pas_bois' : H.z < -15 ? 'pas' : 'pas_sable',
    titre: () => [[4, 3.2, 58], [-8, 1.2, -20]], heure: d => ({ nuit: 'nuit', aube: 'aube', soir: 'soir' }[d?.heure] || 'sel'), carte: [34, 40], sous: 'Le village de chaume, les œillets, la vasière' },
  foret: { nom: 'La Forêt noyée', ferme: 1, si: 'festnoz', carte: [20, 20], sous: 'Des troncs noirs, au large. Personne n’y est encore allé.' },
  ville: { nom: '?', ferme: 1, si: 'fonds', carte: [66, 22], sous: 'Sous l’eau, une cloche sonne trois coups.' },
};
for (const k in ZONES) ZONES[k].id = k;
export const zoneOk = z => ZONES[z] && !ZONES[z].ferme ? z : 'port';
// heures propres au lieu : le « matin » du marais n'est pas celui du port
export const ciel = (z, h) => z === 'marais' && (h === 'matin' || h === 'jour') ? 'sel' : h;
