// Coût d'image d'un match : calcul par image (médiane / 95 %), appels de dessin et triangles, toutes passes comprises
export default async ({ step, ev, until }) => {
  const mes = async (n, k = 50) => console.log(n, await ev(k => { const T = [], r = app.stage.r, rd = r.render; r.render = () => { }; for (let i = 0; i < k; i++) { const t = performance.now(); app.tick(1 / 60); T.push(performance.now() - t); } r.render = rd; T.sort((a, b) => a - b); app.tick(1 / 60); const i = r.info; return `calcul ${T[k >> 1].toFixed(1)} / ${T[k * .95 | 0].toFixed(1)} ms, ${i.render.calls} appels, ${(i.render.triangles / 1000).toFixed(0)} k triangles, ${i.memory.textures} textures`; }, k));
  await step(.4); await mes('présentation', 20); await until(() => { if (app.cine.active) app.cine.finish(); return !app.cine.active && !app.scene.busy && app.scene.sim.wait == null; }, 20); await step(.6); await mes('jeu');
  await ev(() => { const V = app.scene; V.sim.score[0]++; V.play({ k: 'but', p: 9, team: 0, id: V.sim.P[9].id, min: 12, score: V.sim.score }); }); await step(1.2); await mes('but', 20);
};
