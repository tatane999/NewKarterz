// La caméra du match dans les situations types : engagement, milieu, attaque, défense, surfaces
export default async ({ step, shot, ev }) => {
  await step(.3); await ev(() => app.cine.finish()); await step(.8); await shot('engagement');
  const put = (i, x, z) => ev(([i, x, z]) => { const S = app.scene.sim, p = S.P[i]; S.pend = null; app.scene.asked = null; app.scene.face = null; app.scene.hud.close(); S.shot = null; const dx = x - p.x; for (const q of S.P) if (q.pos !== 'GB') { q.x = Math.max(-S.L + 4, Math.min(S.L - 4, q.x + dx * (q.team === p.team ? .8 : .6))); q.imm = 9; } p.x = x; p.z = z; S.take(p); S.ball.x = x; S.ball.z = z; app.scene.own = p.team; }, [i, x, z]);
  const n = await ev(() => app.scene.sim.P.length / 2), L = await ev(() => app.scene.L);
  await put(n - 2, L * .1, 8); await step(1.0); await shot('milieu'); await put(n - 1, L * .62, -6); await step(1.0); await shot('attaque'); await put(2 * n - 1, -L * .1, 5); await step(1.2); await shot('defense'); await put(2 * n - 1, -L * .6, -5); await step(1.0); await shot('danger');
};
