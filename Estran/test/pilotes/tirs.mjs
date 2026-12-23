// Gestes simples vus de près : tir, contre, arrêts. LOT=0,1,… pour n'en jouer que certains
export default async ({ step, shot, ev, until }) => {
  await until(() => { if (app.cine.active) app.cine.finish(); return !app.cine.active && !app.scene.busy && app.scene.sim.wait == null; }, 20); await step(.3);
  const D = [['tir'], ['contre', 1], ['contre', 0], ['arret', 'arret', 0], ['arret', 'poings', 0], ['arret', 'arret', 1]], L = process.env.LOT ? process.env.LOT.split(',').map(i => D[i]) : D;
  for (const [k, x, y] of L) { await ev(([k, x, y]) => { const V = app.scene, S = V.sim, a = S.P.find(p => p.team === 0 && p.id === 'malo') || S.P[9], d = S.P.find(p => p.team === 1 && p.pos === 'DEF'), g = S.P.find(p => p.team === 0 && p.pos === 'GB'); S.shot = { el: 'vent', pow: 90, to: { z: 0 }, from: { x: 0, z: 0 }, team: k === 'arret' ? 1 : 0 }; V.play(k === 'tir' ? { k, p: a.i, pow: 96 } : k === 'contre' ? { k, p: d.i, p0: 90, p1: 40, stop: x } : { k, g: g.i, how: x, goal: !!y, p0: 90, p1: 60 }); }, [k, x, y]); for (let i = 0; i < 9; i++) { await step(.22, .05); await shot(k); } await ev(() => app.cine.active && app.cine.finish()); await step(.3); }
};
