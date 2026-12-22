// Incrustations des cinématiques : carton du nom, bandes, sous-titres. DOM pour des lettres nettes.
import { ELEMENTS } from '../cine/director.js';
export const PALIERS = ['Morte-eau', 'Marée', 'Vive-eau', 'Équinoxe', 'Raz'];
export const ICON = { vent: '<path d="M3 9h11a3 3 0 1 0-3-3M3 13h15a3 3 0 1 1-3 3M3 17h7a2.5 2.5 0 1 1-2.5 2.5"/>', terre: '<path d="M2 20 8 7l4 7 3-5 7 11zM8 7l1.5 5"/>', feu: '<path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 2.5-7C10 8 11 9 11 11c1-2 2-5 1-9z"/>', bois: '<path d="M12 22V9M12 14c-5 0-8-3-8-8 5 0 8 3 8 8zM12 11c0-5 3-8 8-8 0 5-3 8-8 8z"/>' };
export const elIcon = (e, s = 20) => `<svg class="eli el-${e}" viewBox="0 0 24 24" width="${s}" height="${s}">${ICON[e]}</svg>`;
export class CineUI {
  constructor(el) { this.el = el; el.innerHTML = '<div class="cb top"></div><div class="cb bot"></div><div class="cband"><i></i><b></b></div><div class="cname"></div><div class="csub"></div>'; const q = s => el.querySelector(s); this.n = q('.cname'); this.s = q('.csub'); this.bd = q('.cband'); }
  name(tech, lv) { const E = ELEMENTS[tech.el]; const L = tech.nom.split(' '); let k = 0; this.n.innerHTML = `<div class="cn el-${tech.el}"><div class="cn-bar"></div><div class="cn-el">${elIcon(tech.el, 30)}<span>${E.nom}</span></div><div class="cn-t">${L.map(w => `<span class="w">${[...w].map(c => `<i style="--i:${k++}">${c}</i>`).join('')}</span>`).join(' ')}</div><div class="cn-p">${PALIERS[lv - 1]}<em>${'●'.repeat(lv)}${'○'.repeat(5 - lv)}</em></div></div>`; this.n.className = 'cname on'; }
  maree(nous) { let k = 0; this.n.innerHTML = `<div class="cn mh${nous ? '' : ' eux'}"><div class="mh-o"><i></i><i></i></div><div class="cn-t">${['Marée', 'haute'].map(w => `<span class="w">${[...w].map(c => `<i style="--i:${k++}">${c}</i>`).join('')}</span>`).join(' ')}</div></div>`; this.n.className = 'cname on'; }
  nameOut() { if (this.n.classList.contains('on')) this.n.className = 'cname on out'; }
  nameOff() { this.n.className = 'cname'; this.n.innerHTML = ''; }
  bars(k) { this.el.classList.toggle('barred', !!k); }
  band(o) { this.bd.className = 'cband' + (o ? ' on ' + (o.cls || '') : ''); }
  sub(who, txt) { this.s.innerHTML = txt ? (who ? `<b>${who}</b>` : '') + `<span>${txt}</span>` : ''; this.s.className = 'csub' + (txt ? ' on' : ''); }
  title(html) { this.s.innerHTML = html || ''; this.s.className = 'csub big' + (html ? ' on' : ''); }
  clear() { this.n.className = 'cname'; this.n.innerHTML = ''; this.bars(0); this.band(null); this.sub(); }
}
