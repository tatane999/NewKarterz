// Données du jeu : îles, héros, pouvoirs, monstres, boutique.
export const BIOMES = [
  { id: 'prairie', nom: 'Prairie Pompon', sous: 'L’île où tout est trop mignon… sauf eux.', base: 'nuages', R: 27,
    light: { sun: [.5, .78, .42], sunCol: [.78, .66, .46], sky: [.34, .43, .6], gnd: [.2, .22, .3], rim: [.9, .9, .8], hor: 0xc4ecff, zen: 0x3a9cff, fog: [34, 95], night: 0, bloom: .6, vig: [.32, 0x20307a] },
    sol: { a: 0x7ed348, b: 0x5fbf3c, c: 0xa2e65a, p1: 0xf0cf92, p2: 0xe0b574, sable: 0xf2dfa8, f1: 0x8a5a4a, f2: 0xc9926a }, herbe: [0x58b83a, 0xb6f25e, 1],
    eau: [0x2fb6e8, 0x8ff0f0], arbres: ['arbre1', 'arbre2', 'cerisier'], gros: ['rocher1', 'rocher2', 'souche'], petits: [['fleur1', 90], ['fleur2', 70], ['fleur3', 60], ['tulipe', 60], ['champi1', 16], ['buisson', 20], ['buissonneuf', 14]], animaux: ['lapin', 'poussin', 'mouton'], amb: 'petales', papillons: 14, oiseaux: 9, musique: 0,
    monstres: ['gelee', 'champi', 'zinzin', 'petard'], teintes: {}, boss: 'roigelato' },
  { id: 'lagon', nom: 'Lagon Coco', sous: 'Sable chaud, pinces froides.', base: 'mer', R: 28,
    light: { sun: [-.42, .8, .4], sunCol: [.86, .72, .5], sky: [.32, .46, .6], gnd: [.26, .26, .32], rim: [1, .95, .8], hor: 0xbdf4ff, zen: 0x1f9bff, fog: [40, 130], night: 0, bloom: .6, vig: [.3, 0x104a7a] },
    sol: { a: 0xf8e0a4, b: 0xf0d08c, c: 0xffedc0, p1: 0xe6bd78, p2: 0xd8aa66, sable: 0xfff2c8, f1: 0xd8b070, f2: 0xf2d394 }, herbe: [0x59b84a, 0xc8f06a, .22],
    eau: [0x10a5dd, 0x7ff5ea], arbres: ['palmier', 'palmier', 'palmier'], gros: ['rocher1', 'parasol', 'chateausable', 'bouee'], petits: [['etoilemer', 26], ['coquillage', 30], ['corail', 26], ['fougere', 40], ['fleur2', 40], ['buisson', 14]], animaux: ['poussin', 'lapin'], amb: 'eclats', papillons: 8, oiseaux: 14, musique: 1,
    monstres: ['pincou', 'gelee', 'zinzin', 'petard', 'crachou'], teintes: { gelee: 0x7ac8ff }, boss: 'pincemoi' },
  { id: 'bois', nom: 'Bois Luciole', sous: 'La nuit, les champignons chuchotent.', base: 'brume', R: 27,
    light: { sun: [-.35, .75, -.35], sunCol: [.3, .4, .72], sky: [.2, .24, .5], gnd: [.16, .1, .3], rim: [.5, .8, 1.3], hor: 0x4a4fb0, zen: 0x120f40, fog: [26, 80], night: 1, bloom: 1.05, vig: [.45, 0x180a50] },
    sol: { a: 0x3a8a88, b: 0x2a6f7a, c: 0x54a898, p1: 0x7a6aa8, p2: 0x66589a, sable: 0x6fb0b0, f1: 0x3a2f5e, f2: 0x6a5a9a }, herbe: [0x2a7f86, 0x7af0c8, .95],
    eau: [0x2a4fd0, 0x5ae8f0], arbres: ['arbrenuit', 'champigeant', 'champigeant2'], gros: ['cristalbleu', 'cristalrose', 'rocher2', 'souche', 'lanterne'], petits: [['champilum', 70], ['fougere', 70], ['fleur3', 50], ['champi1', 24]], animaux: ['lapin'], amb: 'lucioles', papillons: 16, oiseaux: 0, musique: 2,
    monstres: ['champi', 'zinzin', 'crachou', 'sanglichon', 'gelee'], teintes: { champi: 0xb0a0ff, gelee: 0xc090ff, sanglichon: 0xa0a8ff }, boss: 'hululu' },
  { id: 'volcan', nom: 'Mont Boum-Boum', sous: 'Attention, ça chauffe sérieusement.', base: 'lave', R: 28,
    light: { sun: [.45, .7, -.3], sunCol: [.86, .5, .3], sky: [.36, .26, .38], gnd: [.42, .17, .1], rim: [1.4, .6, .3], hor: 0xff9a5a, zen: 0x5a2350, fog: [32, 100], night: .35, bloom: .95, vig: [.42, 0x40102a] },
    sol: { a: 0x6e5260, b: 0x5a4152, c: 0x86667a, p1: 0xa8806e, p2: 0x94695c, sable: 0x9a5a48, f1: 0x3a2632, f2: 0x7a4a48 }, herbe: [0x9a4a3a, 0xffa53a, .3],
    eau: [0xff5a14, 0xffd23c], arbres: ['arbremort', 'rocherlave', 'rocherlave'], gros: ['cristalfeu', 'crane', 'rocherlave', 'rocher2'], petits: [['cristalfeu', 12], ['champi1', 16], ['tulipe', 40]], animaux: [], amb: 'braises', papillons: 0, oiseaux: 0, musique: 3,
    monstres: ['petard', 'sanglichon', 'pincou', 'crachou', 'zinzin', 'gelee'], teintes: { gelee: 0xffa040, zinzin: 0xffa0a0, sanglichon: 0xff9a80 }, boss: 'magmou' },
];
export const HEROS = [
  { id: 'renarde', nom: 'Flamèche', titre: 'La renarde sabreuse', arme: 'Sabre-feuille', desc: 'Tranche tout autour d’elle. Vive et élégante.', ult: 'Tornade de feuilles', pv: 100, vit: 6.5, couleur: '#ff8a2a', prix: 0, stats: [4, 3, 5] },
  { id: 'panda', nom: 'Bambou', titre: 'Le panda marteleur', arme: 'Maillet géant', desc: 'Lent mais dévastateur : chaque coup fait trembler l’île.', ult: 'Méga Boum', pv: 140, vit: 5.6, couleur: '#e5323e', prix: 0, stats: [5, 5, 2] },
  { id: 'grenouille', nom: 'Bulle', titre: 'La grenouille sorcière', arme: 'Bulles magiques', desc: 'Ses bulles poursuivent les monstres toutes seules.', ult: 'Pluie d’étoiles', pv: 85, vit: 6.2, couleur: '#7be356', prix: 250, stats: [3, 2, 4] },
  { id: 'manchot', nom: 'Cap. Glaçon', titre: 'Le manchot pirate', arme: 'Canon à main', desc: 'Des boulets explosifs. Discrétion : zéro.', ult: 'Bordée royale', pv: 110, vit: 5.9, couleur: '#3a8fff', prix: 500, stats: [5, 3, 3] },
];
// Pouvoirs : txt(n) = description du niveau n
export const POUVOIRS = {
  arme: { nom: 'Maîtrise', ic: 'arme', max: 5, c: '#ff8a2a', txt: n => ['Attaque de base +35 % et plus large', 'Attaque plus rapide', 'Coup double !', 'Attaque +50 % et géante', 'ÉVOLUTION : attaque légendaire'][n - 1] },
  etoiles: { nom: 'Étoiles filantes', ic: 'etoile', max: 5, c: '#ffc93c', txt: n => ['2 étoiles tournent autour de toi', '3 étoiles, plus rapides', '4 étoiles, plus loin', '5 étoiles, dégâts +60 %', 'ÉVOLUTION : double anneau d’étoiles'][n - 1] },
  eclair: { nom: 'Coup de foudre', ic: 'eclair', max: 5, c: '#ffe03a', txt: n => ['La foudre rebondit sur 3 monstres', '4 rebonds, plus fréquent', '6 rebonds, dégâts +50 %', '2 éclairs à la fois', 'ÉVOLUTION : tempête électrique'][n - 1] },
  dragon: { nom: 'Bébé dragon', ic: 'dragonnet', max: 5, c: '#37c8a0', txt: n => ['Un dragonnet crache du feu pour toi', 'Il crache plus vite', 'Un deuxième dragonnet !', 'Boules de feu explosives', 'ÉVOLUTION : trois dragons en furie'][n - 1] },
  pasteque: { nom: 'Pastèques-bombes', ic: 'pasteque', max: 5, c: '#4cd060', txt: n => ['Lance une pastèque explosive', '2 pastèques', 'Explosion plus large', '3 pastèques, dégâts +50 %', 'ÉVOLUTION : bombardement fruité'][n - 1] },
  banane: { nom: 'Banane-boomerang', ic: 'banane', max: 5, c: '#ffd82a', txt: n => ['Une banane part et revient', '2 bananes', 'Plus grosses et plus loin', '3 bananes, dégâts +50 %', 'ÉVOLUTION : ronde de bananes'][n - 1] },
  piment: { nom: 'Pas de feu', ic: 'piment', max: 5, c: '#ff4a1f', txt: n => ['Tu laisses des flammes derrière toi', 'Les flammes durent plus longtemps', 'Flammes plus larges', 'Dégâts de feu ×2', 'ÉVOLUTION : traînée de lave'][n - 1] },
  givre: { nom: 'Onde de givre', ic: 'flocon', max: 5, c: '#7adfff', txt: n => ['Une onde gèle les monstres proches', 'Onde plus large', 'Plus fréquente, dégâts +50 %', 'Gel plus long', 'ÉVOLUTION : blizzard éclatant'][n - 1] },
  carotte: { nom: 'Carottes-fusées', ic: 'carotte', max: 5, c: '#ff7a1a', txt: n => ['2 carottes à tête chercheuse', '3 carottes', 'Explosion plus large', '5 carottes', 'ÉVOLUTION : salve de 8 carottes'][n - 1] },
  vitesse: { nom: 'Bottes ailées', ic: 'botte', max: 3, passif: 1, c: '#2f8ef0', txt: () => 'Déplacement +10 %, sprint plus fréquent' },
  force: { nom: 'Gant de boxe', ic: 'gant', max: 4, passif: 1, c: '#e5323e', txt: () => 'Tous les dégâts +15 %' },
  cadence: { nom: 'Réveil fou', ic: 'horloge', max: 4, passif: 1, c: '#ffb31f', txt: () => 'Tout attaque 12 % plus vite' },
  aimant: { nom: 'Super aimant', ic: 'aimant', max: 3, passif: 1, c: '#e5323e', txt: () => 'Attire les gemmes de plus loin, +8 % d’expérience' },
  vie: { nom: 'Gros cœur', ic: 'coeur', max: 4, passif: 1, c: '#ff2f55', txt: () => 'PV max +25, régénération, et soin immédiat' },
  chance: { nom: 'Trèfle doré', ic: 'trefle', max: 3, passif: 1, c: '#3fd65a', txt: () => 'Coups critiques +10 %, plus de trésors' },
};
export const MONSTRES = {
  gelee: { pv: 20, vit: 2.5, deg: 9, r: .5, xp: 1, h: 1, s: 1.05 }, champi: { pv: 15, vit: 3.7, deg: 8, r: .42, xp: 1, h: 1.1, s: 1 },
  zinzin: { pv: 12, vit: 3.9, deg: 7, r: .4, xp: 1, h: 1.4, s: 1.05, vol: 1 }, petard: { pv: 22, vit: 3.3, deg: 22, r: .42, xp: 2, h: 1.1, s: 1.05 },
  sanglichon: { pv: 62, vit: 2.4, deg: 15, r: .6, xp: 3, h: 1.1, s: 1.15 }, crachou: { pv: 34, vit: 0, deg: 9, r: .45, xp: 2, h: 1.4, s: 1.15 },
  pincou: { pv: 44, vit: 2.9, deg: 11, r: .55, xp: 2, h: .9, s: 1.1 },
};
export const BOSS = {
  roigelato: { nom: 'Roi Gélato', titre: 'Souverain des flaques', pv: 3200, r: 1.7, h: 3.4, s: 1.05 },
  pincemoi: { nom: 'Général Pincemoi', titre: 'Terreur des orteils', pv: 9500, r: 1.8, h: 2.8, s: 1.15 },
  hululu: { nom: 'Reine Hululu', titre: 'Elle ne dort jamais', pv: 24000, r: 1.4, h: 3.6, s: 1.15 },
  magmou: { nom: 'Magmou le Grand', titre: 'Dragon en surchauffe', pv: 60000, r: 1.8, h: 4.4, s: 1.2 },
};
export const BOUTIQUE = [
  { id: 'pv', nom: 'Santé de fer', ic: 'coeur', max: 6, prix: 40, d: n => `PV max +${n * 12}` },
  { id: 'force', nom: 'Gros biceps', ic: 'gant', max: 6, prix: 50, d: n => `Dégâts +${n * 7} %` },
  { id: 'vit', nom: 'Turbo baskets', ic: 'botte', max: 4, prix: 45, d: n => `Vitesse +${n * 3} %` },
  { id: 'or', nom: 'Flair à trésor', ic: 'piece', max: 5, prix: 40, d: n => `Pièces gagnées +${n * 15} %` },
  { id: 'chance', nom: 'Bonne étoile', ic: 'trefle', max: 4, prix: 60, d: n => `Critiques +${n * 3} %` },
  { id: 'vie2', nom: 'Seconde chance', ic: 'dragonnet', max: 1, prix: 300, d: () => 'Une résurrection par partie' },
];
