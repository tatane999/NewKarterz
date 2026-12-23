// Conduite de balle vue de profil : foulée, ballon poussé, poussière d'appui. Mesure aussi l'écart pied-ballon.
export default async ({ step, shot, ev, page }) => {
  for (let i = 0; i < 40 && await ev(() => app.cine.active || app.scene.busy); i++) { await step(.35, .05); await page.waitForTimeout(10); } await ev(() => { const S = app.scene.sim, p = S.P.find(q => q.team === 0 && q.pos === 'ATT') || S.P[5]; S.take(p); p.imm = 99; p.x = -8 * Math.sign(S.gx(0)); p.z = 3; globalThis.Pp = p; for (const q of S.P) if (q !== p && q.pos !== 'GB') { q.x = 14 * (q.team ? 1 : -1); q.z = -14; q.cd = 99; } });
  const L = []; for (let i = 0; i < 40; i++) { await ev(() => { const S = app.scene.sim; if (S.ball.own !== Pp.i) S.take(Pp); Pp.imm = 99; S.order(Pp.i, [[S.gx(0) * .8, 3]]); }); await step(1 / 30, 1 / 60); if (i < 8) continue;
    L.push(await ev(() => { const M = app.scene, c = M.ch[Pp.i], q = c.root.position, b = M.ball.position; return [+Math.hypot(b.x - q.x, b.z - q.z).toFixed(2), +c.speed.toFixed(1)]; }));
    if (i % 6 === 0) await shot('jeu' + i); if (i % 4 === 0) { await ev(() => { const M = app.scene, c = M.ch[Pp.i], q = c.root.position, k = app.stage.camera; k.fov = 40; k.position.set(q.x - 1.2, 1.3, q.z + 6.4); k.lookAt(q.x - .2, .8, q.z); k.updateProjectionMatrix(); }); await shot('c' + i); } }
  console.log(L.map(a => a.join('@')).join(' '));
};
