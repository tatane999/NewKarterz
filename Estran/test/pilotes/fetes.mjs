// Célébrations de but : les styles demandés (STYLES=3,4,5,6), sept images chacune
export default async ({ step, shot, ev, until }) => {
  await until(() => { if (app.cine.active) app.cine.finish(); return !app.cine.active && !app.scene.busy && app.scene.sim.wait == null; }, 20); await step(.3);
  for (const s of (process.env.STYLES || '3,4,5,6').split(',').map(Number)) { await ev(s => { const V = app.scene, i = 9 + s % 2; V.ch[i].def.fete = s; V.sim.score[0]++; V.play({ k: 'but', p: i, team: 0, id: V.sim.P[i].id, min: 12, score: V.sim.score }); }, s); for (let i = 0; i < 7; i++) { await step(i ? .6 : .5); await shot('s' + s); } await ev(() => app.cine.finish()); await step(.4); }
};
