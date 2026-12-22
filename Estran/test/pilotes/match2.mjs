// tirs, contre, arrêts, but
export default async ({ step, shot, ev, until }) => {
  await ev(() => { app.scene.o.vite = 0; }); await step(.4); await ev(() => app.cine.finish()); await step(.8);
  const put = (i, x, z) => ev(([i, x, z]) => { const S = app.scene.sim, p = S.P[i]; p.x = x; p.z = z; p.imm = 5; S.take(p); for (const q of S.P) if (q.team && q.pos !== 'GB') { q.x = 5 + q.n; q.z = -20; } S.ball.x = x; S.ball.z = z; }, [i, x, z]);
  await put(10, 24, 3); await step(.2); await ev(() => app.scene.sim.askShot()); await step(.5); await shot('choix-tir'); await ev(() => document.querySelector('.opt').click()); await new Promise(r => setTimeout(r, 180)); await step(.1); for (const t of [.35, .2, .25]) { await step(t); await shot('tir'); } await until(() => !app.cine.active, 5); await step(.3); await shot('vol'); await until(() => app.cine.active, 5); for (const t of [.3, .35, .2, .35, .5]) { await step(t); await shot('arret'); }
  await until(() => !app.cine.active, 8); await step(.4); await shot('apres');
  // tir adverse : choix du gardien
  await until(() => !app.scene.busy && !app.scene.sim.wait, 12); await ev(() => { const S = app.scene.sim, p = S.P.find(q => q.team && q.pos === 'ATT'); p.x = -26; p.z = -4; S.take(p); for (const q of S.P) if (!q.team && q.pos !== 'GB') { q.x = 0; q.z = 20; } S._tir(p, { id: 'tir' }); }); await step(.2); await until(() => app.scene.asked, 8); await step(.4); await shot('choix-arret'); await ev(() => [...document.querySelectorAll('.opt')][1].click()); await new Promise(r => setTimeout(r, 180)); await step(.1); for (const t of [.45, .3, .3, .4]) { await step(t); await shot('poings'); }
};
