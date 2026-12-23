// Une coiffure garde sa silhouette : une mèche peut suivre le vent et la course, jamais se retourner.
/** Écart (radians) réellement montré pour un écart voulu a, borné en douceur par le maximum m. */
export const retenu = (a, m) => m * Math.tanh(a / m);
/** Écart maximal du maillon i d'une chaîne nommée n (court : cheveux courts, tenus à la racine). */
export const ecartMax = (n, i, court) => n[0] === 'R' ? 1.25 : court ? (n === 'front' ? .15 : n === 'haut' ? .18 : .22) : i ? .95 : .62;
