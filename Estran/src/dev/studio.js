// Atelier : planches de contrôle (personnages, poses, techniques). Développement uniquement.
import * as THREE from 'three';
import { Stage, G } from '../gfx/core.js'; import { toonMat } from '../gfx/toon.js'; import { load, A } from '../assets.js';
import { loadBody, Character } from '../chars/character.js'; import { loadClips } from '../chars/anim.js'; import { PLAYERS } from '../data/players.js'; import { KITS } from '../data/teams.js';
globalThis.__DEBUG = true; const Q = new URLSearchParams(location.search);
(async () => {
  await load([['body', 'body.json'], ['bodyb', 'body.bin'], ['clips', 'clips.json'], ['clipsb', 'clips.bin']]); await document.fonts.load('800 20px "Barlow Condensed"'); loadBody(A.body, A.bodyb); loadClips(A.clips, A.clipsb);
  const st = new Stage(document.getElementById('c')); st.maxDpr = +(Q.get('dpr') || 1); st.resize(innerWidth, innerHeight); const sc = st.scene; sc.background = new THREE.Color(Q.get('bg') || '#9cc6de');
  const gr = new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), n = gr.attributes.position.count; gr.setAttribute('aCol', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1).map((_, i) => [.93, .84, .66][i % 3]), 3)); gr.setAttribute('aAo', new THREE.BufferAttribute(new Float32Array(n).fill(1), 1)); sc.add(new THREE.Mesh(gr, toonMat({ rim: 0 })));
  const ids = (Q.get('p') || 'malo').split(','), kit = KITS[Q.get('kit') || 'bernicles'], clip = Q.get('clip'), hd = Q.get('hd') !== '0'; const chars = []; const cols = +(Q.get('cols') || ids.length), gap = +(Q.get('gap') || .95);
  const list = ids[0] === 'all' ? Object.keys(PLAYERS) : ids; list.forEach((id, i) => { const d = PLAYERS[id]; const c = new Character(d, { kit: Q.get('civ') ? null : (d.pos === 'GB' ? KITS[(Q.get('kit') || 'bernicles') + 'G'] || kit : kit), num: d.num ?? i + 1, hd, lod: hd ? 0 : 1, keeper: d.pos === 'GB', captain: id === 'malo' }); const r = Math.floor(i / cols); c.root.position.set(((i % cols) - (cols - 1) / 2) * gap, 0, -r * 1.6); c.root.rotation.y = +(Q.get('yaw') || 0) * Math.PI / 180; sc.add(c.root); if (Q.get('e')) c.setFace(Q.get('e')); chars.push(c); });
  if (Q.get('faces')) { const E = ['neutre', 'calme', 'sourire', 'rire', 'fache', 'cri', 'choc', 'triste', 'mal', 'ferme']; chars.forEach((c, i) => c.setFace(E[i % 10])); }
  if (clip) { const N = +(Q.get('n') || chars.length); chars.forEach((c, i) => { const a = c.play(clip, { fin: 0, hold: true, rate: 0, root: Q.get('root') || 'y' }); a.t = a.from + (a.to - a.from) * (N > 1 ? i / (N - 1) : +(Q.get('t') || 0)); }); }
  if (Q.get('speed')) chars.forEach((c, i) => { c.speed = +Q.get('speed'); c.cycle = i / chars.length; });
  const cy = +(Q.get('cy') || .95), dist = +(Q.get('d') || 6), el = +(Q.get('el') || 5) * Math.PI / 180, az = +(Q.get('az') || 0) * Math.PI / 180, cx = +(Q.get('cx') || 0); st.camera.fov = +(Q.get('fov') || 22); st.camera.position.set(cx + Math.sin(az) * Math.cos(el) * dist, cy + Math.sin(el) * dist, Math.cos(az) * Math.cos(el) * dist); st.camera.lookAt(cx, cy, 0); st.camera.updateProjectionMatrix(); st.shadowSize = 8; st.shadowFocus.set(0, 0, -1);
  for (let i = 0; i < 3; i++) { chars.forEach(c => c.update(i ? .0001 : .016)); } st.render(); document.title = 'ok'; globalThis.st = st;
})().catch(e => { document.title = 'err'; console.error(e.stack || e); });
