// Les quatre duels simples, sept images chacun. LOT=0..3 pour n'en jouer qu'un
export default async ({ step, shot, ev, until }) => {
  await until(() => { if (app.cine.active) app.cine.finish(); return !app.cine.active && !app.scene.busy && app.scene.sim.wait == null; }, 20); await step(.3);
  const D = [['dribble', 'tacle', 1], ['force', 'contact', 1], ['dribble', 'contact', 0], ['force', 'tacle', 0]], L = process.env.LOT ? process.env.LOT.split(',').map(i => D[i]) : D;
  for (const [ca, cd, win] of L) { await ev(([ca, cd, win]) => { const V = app.scene, S = V.sim, a = S.P.find(p => p.team === 0 && p.id === 'malo') || S.P[9], d = S.P.find(p => p.team === 1 && p.pos !== 'GB'); V.play({ k: 'duel', a: a.i, d: d.i, ca, cd, win, w: win ? a.i : d.i, l: win ? d.i : a.i }); }, [ca, cd, win]); for (let i = 0; i < 8; i++) { await step(.2, .05); await shot('d'); } await ev(() => app.cine.active && app.cine.finish()); await step(.4); }
};
