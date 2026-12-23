// part des touffes dessinées selon la netteté que tient le téléphone (1 = il suit)
export const densite = net => .35 + .65 * Math.max(0, Math.min(1, (net - .55) / .45));
