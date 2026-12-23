// La signature de chacun après un but : IDS=malo,nour… une image par joueur
export default async ({ step, shot, ev, until }) => {
  await until(() => { if (app.cine.active) app.cine.finish(); return !app.cine.active && !app.scene.busy && app.scene.sim.wait == null; }, 20); await step(.3); const n = await ev(() => app.scene.sim.P.filter(p => p.team === 0).length);
  const L = (process.env.IDX || '').split(',').filter(Boolean).map(Number); for (const i of L.length ? L : [...Array(n).keys()]) { await ev(i => { const V = app.scene; V.play({ k: 'but', p: i, team: 0, id: V.sim.P[i].id, min: 12, score: V.sim.score }); }, i); await step(3.95, .12); await shot('p' + String(i).padStart(2, '0')); await ev(() => app.cine.finish()); await step(.3); }
};
