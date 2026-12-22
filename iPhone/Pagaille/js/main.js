// Démarrage, boucle, contrôles, sauvegarde.
import { THREE, U, G, Gfx, loadModels } from './gfx.js';
import { Game } from './game.js';
import { UI, logo } from './ui.js';
import { Sound } from './audio.js';
import { faireIcones } from './icones.js';
import { POUVOIRS, HEROS, BOUTIQUE, BOSS } from './data.js';
const Q = new URLSearchParams(location.search), KEY = 'pagaille-1', $ = s => document.querySelector(s), pas = () => new Promise(r => setTimeout(r, 0));
window.GG = G;
const app = window.app = {
  save: { pieces: 0, shop: {}, heros: ['renarde', 'panda'], hero: 'renarde', record: null, musique: true, sons: true, secousses: true, qualite: null, vu: 0 }, last: 0,
  store() { try { localStorage.setItem(KEY, JSON.stringify(this.save)); } catch { } }, unlock() { this.snd.unlock(); },
  setQ(q) { this.gfx.setQuality(q); this.game.setQ(q); },
  home() { const g = this.game; g.loadIsland(0); g.title(this.save.hero); this.ui.title(); },
};
try { Object.assign(app.save, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch { }

const MSG = ['On gonfle les nuages…', 'On coiffe les moutons…', 'On énerve les champignons…', 'On cache les trésors…', 'On taille les carottes…'];
async function boot() {
  const bar = $('#load b'), msg = $('#load p'); let n = 0; const et = async k => { bar.style.transform = `scaleX(${k})`; msg.textContent = MSG[Math.min(MSG.length - 1, n++)]; await pas(); await new Promise(r => requestAnimationFrame(r)); };
  await et(.35); loadModels(); await et(.5); try { await Promise.race([Promise.all([document.fonts.load('40px Lilita', 'BOUM 0123'), document.fonts.load('16px Nunito', 'abc')]), new Promise(r => setTimeout(r, 4000))]); } catch { }
  let gfx; try { gfx = app.gfx = new Gfx($('#jeu')); } catch (e) { msg.textContent = 'Ce navigateur ne sait pas afficher la 3D (WebGL 2 est nécessaire).'; return; }
  if (Q.get('dpr')) gfx.forceDpr = +Q.get('dpr'); const snd = app.snd = new Sound(app.save); await et(.6); const ui = app.ui = new UI(app); const game = app.game = new Game(gfx, snd, ui, app.save); await et(.75);
  const f = { dir: [.35, .16, 1], zoom: .92 }, L = [...new Set([...Object.values(POUVOIRS), ...BOUTIQUE].map(p => p.ic).filter(i => i !== 'arme').concat('piece', 'coeur'))].map(i => [i, i, i === 'dragonnet' ? { zoom: .9 } : {}]); for (const h of HEROS) L.push(['arme_' + h.id, h.id, { bone: 'weapon', seul: 1, dir: h.id === 'manchot' ? [1, .5, .5] : [.75, .3, 1], zoom: 1.02, roll: -.5 }]); for (const b in BOSS) L.push([b, b, f]); ui.setIcons(faireIcones(gfx, L)); await et(.88);
  app.setQ(Q.get('q') !== null ? +Q.get('q') : app.save.qualite ?? 2); game.loadIsland(+(Q.get('b') || 0) % 4); game.title(app.save.hero); ui.title(); await et(.95); game.warm(); game.update(.016); gfx.render(); await et(1); $('#load').classList.add('fini'); setTimeout(() => $('#load').remove(), 600); window.ready = 1; requestAnimationFrame(tick);
}
// ---------- boucle ----------
let acc = 0, cnt = 0, bas = 0;
function tick(t) {
  requestAnimationFrame(tick); const g = app.game; let dt = app.last ? (t - app.last) / 1000 : .016; app.last = t; const raw = dt; dt = Math.min(dt, .05); keys(); pad(); if (window.bot) window.bot(g, dt); const n = window.vite || 1; for (let i = 0; i < n; i++) g.update(dt); app.snd.seq(); if (!window.norender) app.gfx.render();
  if (app.save.qualite === null && !g.paused && g.state === 'jeu' && !document.hidden && raw < .25) { acc += raw; if (++cnt >= 100) { const m = acc / cnt; acc = cnt = 0; if (m > .0212 && app.gfx.quality > 0) { if (++bas > 1) { bas = 0; app.setQ(app.gfx.quality - 1); } } else bas = 0; } }
}
// ---------- contrôles ----------
const K = {}; let joy = null, tapT = 0; const cv = $('#jeu');
const inGame = () => ['jeu', 'intro', 'bossintro'].includes(app.game?.state) && !app.game.paused;
function setJoy(x, y) { const R = 52; let dx = x - joy.x, dy = y - joy.y, l = Math.hypot(dx, dy); if (l > R) { const k = (l - R) / l; joy.x += dx * k; joy.y += dy * k; dx = x - joy.x; dy = y - joy.y; l = R; } joy.m = Math.max(joy.m, l); const v = Math.min(1, Math.max(0, l - 6) / 30), I = app.game.in; I.x = l ? dx / l * v : 0; I.y = l ? dy / l * v : 0; const e = app.ui.joy$; e.style.transform = `translate(${joy.x}px,${joy.y}px)`; e.firstChild.style.transform = `translate(${dx}px,${dy}px)`; }
cv.addEventListener('pointerdown', e => { e.preventDefault(); app.unlock?.(); if (!app.game) return; if (app.game.state === 'titre') { app.sw = e.clientX; return; } if (!inGame()) return; if (joy) { app.game.in.dash = 1; return; } joy = { id: e.pointerId, x: e.clientX, y: e.clientY, m: 0, t: performance.now() }; app.ui.joy$.hidden = false; setJoy(e.clientX, e.clientY); });
addEventListener('pointermove', e => { if (joy && e.pointerId === joy.id) setJoy(e.clientX, e.clientY); });
const fin = e => { if (app.sw !== undefined && app.game?.state === 'titre' && !app.ui.scr$.classList.contains('plein')) { const d = e.clientX - app.sw; app.sw = undefined; if (Math.abs(d) > 40) { app.ui.hero(d < 0 ? 1 : -1); app.snd.play('clic', .6); } else if (e.type === 'pointerup' && Math.abs(d) < 10) { app.game.P.win = 1; app.snd.play('saut', .6); setTimeout(() => app.game.P && (app.game.P.win = 0), 1200); } } if (joy && e.pointerId === joy.id) { if (e.type === 'pointerup' && joy.m < 12 && performance.now() - joy.t < 220) app.game.in.dash = 1; joy = null; app.game.in.x = app.game.in.y = 0; app.ui.joy$.hidden = true; } app.unlock?.call(app); };
addEventListener('pointerup', fin); addEventListener('pointercancel', fin);
addEventListener('pointerdown', e => { const b = e.target.closest?.('#dash,#ult'); if (b && inGame()) { app.game.in[b.id] = 1; b.classList.add('app'); setTimeout(() => b.classList.remove('app'), 130); } }, true);
for (const n of ['gesturestart', 'dblclick', 'contextmenu', 'selectstart']) document.addEventListener(n, e => e.preventDefault()); document.addEventListener('touchmove', e => { if (!e.target.closest?.('.liste,.boite')) e.preventDefault(); }, { passive: false }); for (const n of ['touchend', 'click', 'keydown']) addEventListener(n, () => app.snd && app.unlock(), { passive: true });
addEventListener('keydown', e => { K[e.code] = 1; const g = app.game; if (!g) return; if (['Space', 'ShiftLeft'].includes(e.code) && inGame()) { g.in.dash = 1; e.preventDefault(); } if (['KeyE', 'Enter', 'KeyX'].includes(e.code) && inGame()) g.in.ult = 1; if (['Escape', 'KeyP'].includes(e.code)) app.ui.modal === 'pause' ? app.ui.resume() : app.ui.pause(); if (/^(Digit|Numpad)[123]$/.test(e.code) && app.ui.modal === 'cartes') document.querySelectorAll('.carte')[+e.code.slice(-1) - 1]?.click(); }); addEventListener('keyup', e => K[e.code] = 0); addEventListener('blur', () => { for (const k in K) K[k] = 0; });
let kb = 0; function keys() { const x = (K.ArrowRight || K.KeyD ? 1 : 0) - (K.ArrowLeft || K.KeyA ? 1 : 0), y = (K.ArrowDown || K.KeyS ? 1 : 0) - (K.ArrowUp || K.KeyW ? 1 : 0), I = app.game.in; if (x || y) { const l = Math.hypot(x, y); I.x = x / l; I.y = y / l; kb = 1; } else if (kb) { kb = 0; I.x = I.y = 0; } }
let pb = {}, pd = 0; function pad() { let p; try { p = [...(navigator.getGamepads?.() || [])].find(x => x); } catch { return; } if (!p) return; const I = app.game.in, x = p.axes[0], y = p.axes[1], l = Math.hypot(x, y), on = i => { const v = p.buttons[i]?.pressed, w = v && !pb[i]; pb[i] = v; return w; }; if (l > .22) { I.x = x; I.y = y; pd = 1; } else if (pd) { pd = 0; I.x = I.y = 0; } const a = on(0), b = on(1), s = on(9); if (inGame()) { if (a) I.dash = 1; if (b) I.ult = 1; } else if (a) document.querySelector('#scr .carte, #scr .gros')?.click(); if (s) app.ui.modal === 'pause' ? app.ui.resume() : app.ui.pause(); }
const rs = () => { if (app.gfx) { app.gfx.resize(); if (app.game) app.game.camSnap = 1; } }; addEventListener('resize', rs); addEventListener('orientationchange', () => setTimeout(rs, 250));
document.addEventListener('visibilitychange', () => { if (document.hidden) { if (app.game?.state === 'jeu') app.ui.pause(); app.snd?.c?.suspend?.(); } else { app.last = 0; if (app.snd?.c) app.unlock(); } });
$('#load .lg').innerHTML = logo(); boot().catch(e => { console.error(e); $('#load p').textContent = 'Oups, le jeu n’a pas pu démarrer : ' + e.message; });
