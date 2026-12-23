// part des touffes dessinées selon la netteté que tient le téléphone (1 = il suit)
export const densite = net => Math.min(1, .35 + .65 * Math.max(0, (net - .55) / .45) + 1e-9);
