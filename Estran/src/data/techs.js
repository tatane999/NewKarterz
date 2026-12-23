// Super-techniques. type : tir, dribble, defense, arret. pui = puissance au palier 1, pt = coût, duo = second joueur requis.
export const TECHS = {
  rafale: { nom: 'Rafale de Suroît', el: 'vent', type: 'tir', pui: 46, pt: 28, txt: "Le vent du large s'enroule autour du ballon." },
  goeland: { nom: 'Goéland Plongeant', el: 'vent', type: 'tir', pui: 52, pt: 32, txt: "Il monte haut, repère le but, et tombe comme une pierre." },
  suroit2: { nom: 'Grand Frais', el: 'vent', type: 'tir', pui: 78, pt: 50, duo: 1, txt: "À deux, le vent change de nom." },
  forge: { nom: 'Enclume Ardente', el: 'feu', type: 'tir', pui: 60, pt: 36, txt: "Le ballon est chauffé à blanc, puis frappé tant qu'il est chaud." },
  harpon: { nom: 'Harpon Fantôme', el: 'bois', type: 'tir', pui: 50, pt: 30, txt: "Le vieux bois des mâts se souvient de la pêche." },
  briselames: { nom: 'Brise-Lames', el: 'terre', type: 'tir', pui: 72, pt: 44, txt: "Huit tonnes de béton, un seul pas d'élan." },
  baleine: { nom: "L'Appel du Large", el: 'vent', type: 'tir', pui: 110, pt: 70, txt: "On raconte qu'elle a répondu, un soir de finale." },
  brume: { nom: 'Pas de Brume', el: 'vent', type: 'dribble', pui: 42, pt: 22, txt: "On entend courir. On ne voit personne." },
  feufollet: { nom: 'Feu Follet', el: 'feu', type: 'dribble', pui: 44, pt: 24, txt: "Trois silhouettes de flamme, une seule a le ballon." },
  algues: { nom: 'Valse des Algues', el: 'bois', type: 'dribble', pui: 42, pt: 22, txt: "Un tour de danse, et les chevilles d'en face sont nouées." },
  menhir: { nom: 'Saute-Menhir', el: 'terre', type: 'dribble', pui: 46, pt: 26, txt: "Le sol se lève, alors autant marcher dessus." },
  phare: { nom: 'Coup de Phare', el: 'vent', type: 'dribble', pui: 58, pt: 34, txt: "Un éclat toutes les cinq secondes. Il en suffit d'un." },
  casier: { nom: 'Casier à Homards', el: 'bois', type: 'defense', pui: 44, pt: 22, txt: "Facile d'y entrer." },
  goemon: { nom: 'Marée Verte', el: 'bois', type: 'defense', pui: 60, pt: 36, txt: "Quelque chose de très long dort sous la pelouse." },
  ardoise: { nom: "Mur d'Ardoise", el: 'terre', type: 'defense', pui: 44, pt: 22, txt: "Il pleut souvent, ici. Les toits sont solides." },
  fumoir: { nom: 'Pinces du Fumoir', el: 'feu', type: 'defense', pui: 46, pt: 24, txt: "Dans la fumée, deux yeux, puis deux pinces." },
  vanne: { nom: 'Fermeture des Vannes', el: 'terre', type: 'defense', pui: 56, pt: 32, txt: "Passage interdit par arrêté de la Compagnie." },
  dolmen: { nom: 'Main de Dolmen', el: 'terre', type: 'arret', pui: 50, pt: 28, txt: "Cinq mille ans qu'elle attend un ballon." },
  chalut: { nom: 'Coup de Chalut', el: 'bois', type: 'arret', pui: 58, pt: 32, txt: "Rien ne passe entre les mailles. Pas même le vent." },
  lampe: { nom: 'Grande Lampe', el: 'feu', type: 'arret', pui: 54, pt: 30, txt: "Une flamme qu'on n'a jamais laissée s'éteindre." },
  // ---------- Kerhalen
  sel: { nom: 'Fleur de Sel', el: 'terre', type: 'tir', pui: 64, pt: 38, txt: "Un an de patience, une seconde pour cueillir." },
  echasse: { nom: 'Échasse Blanche', el: 'bois', type: 'tir', pui: 66, pt: 40, txt: "Vu d'assez haut, un gardien, c'est très petit." },
  miroir: { nom: 'Miroir des Œillets', el: 'vent', type: 'dribble', pui: 54, pt: 30, txt: "Elle est partie à gauche. Son reflet aussi. Pas la même gauche." },
  mulon: { nom: 'Grand Mulon', el: 'terre', type: 'defense', pui: 58, pt: 32, txt: "Trois tonnes de sel. À pousser avec le nez." },
  gabelle: { nom: 'La Gabelle', el: 'feu', type: 'arret', pui: 62, pt: 34, txt: "Tout ce qui passe se pèse. Ce qui pèse trop ne passe pas." },
};
for (const k in TECHS) TECHS[k].id = k;
export const TYPES = { tir: 'Tir', dribble: 'Dribble', defense: 'Défense', arret: 'Arrêt' };
