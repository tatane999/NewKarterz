// Déplacements de défense : vue rapprochée d'un défenseur qui recule puis coulisse devant le porteur
export default async ({ step, shot, ev, until }) => {
  await until(() => { if (app.cine.active) app.cine.finish(); return !app.cine.active && !app.scene.busy && app.scene.sim.wait == null; }, 20); await step(.3); const vu = {};
  for (let i = 0; i < 16; i++) { await until(() => { if (app.cine.active) app.cine.finish(); document.querySelector('.ask.on .opt:not(.off)')?.click(); return !app.scene.sim.pend && !app.scene.busy && !app.cine.active; }, 12); await step(.5); const n = await ev(() => { const V = app.scene, d = V.ch.filter(c => c.sens && c.speed > .8).map(c => c.def.surnom + ':' + c.sens + ':' + c.speed.toFixed(1)); return d.join(' '); }); console.log(n); await shot('d'); }
};
