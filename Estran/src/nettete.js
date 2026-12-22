// La netteté s'adapte au téléphone. Baisser la résolution ne sert que si c'est elle qui ralentit : on essaie, on mesure, et on revient si ça n'a rien changé
// (économie d'énergie d'iOS, page intégrée : le système plafonne à 30 images/s et flouter n'y ferait rien).
const LOT = 40, MIN = .55, med = L => { const a = [...L].sort((x, y) => x - y); return a[a.length >> 1]; };
export class Nettete {
  constructor() { this.k = 1; this.L = []; this.plafond = false; this.essai = null; this.bon = 0; this.sage = 5; this.ips = 60; }
  // une image vient de durer dt secondes ; renvoie vrai si la netteté a changé
  image(dt) {
    if (dt > .25) return false; const L = this.L; L.push(dt * 1000); if (L.length < LOT) return false; const m = med(L), k0 = this.k; L.length = 0; this.ips = Math.round(1000 / m); const E = this.essai;
    if (E) { if (m < 20) { this.essai = null; this.plafond = false; this.bon = 0; } // la baisse suffit : on la garde
      else if (m < E.m * .86 || this.k > MIN && !E.fond) { if (this.k > MIN) { this.k = Math.max(MIN, this.k * .82); E.fond = this.k <= MIN; } else this._net(); } // on descend encore un peu avant de juger
      else this._net(); return this.k !== k0; }
    if (this.plafond) { if (m < 22) { this.plafond = false; this.bon = 0; } else if (m > 40) { this.k = Math.max(MIN, this.k - .1); this.sage = Math.min(60, this.sage * 2); } else if (m < 35 && this.k < 1 && ++this.bon > this.sage) { this.bon = 0; this.k = Math.min(1, this.k + .08); } return this.k !== k0; }
    if (m > 20.5) { this.essai = { m, k: this.k }; this.sage = Math.min(60, this.sage * 2); this.bon = 0; this.k = Math.max(MIN, this.k * .85); } else if (m < 17.4 && this.k < 1 && ++this.bon > this.sage) { this.bon = 0; this.k = Math.min(1, this.k + .05); }
    return this.k !== k0;
  }
  // même au plus flou, on ne tient pas 60 : autant garder 30 images bien nettes
  _net() { this.k = 1; this.essai = null; this.plafond = true; this.bon = 0; }
}
