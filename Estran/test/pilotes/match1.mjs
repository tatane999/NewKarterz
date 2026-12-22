export default async ({ step, shot, ev, until }) => {
  await step(.4); await shot('intro1'); await step(1.2); await shot('intro2'); await step(1.4); await shot('intro3'); await ev(() => app.cine.skip()); await step(.6); await shot('jeu0'); await step(1.5); await shot('jeu1');
  console.log('duel?', await until(() => app.scene.asked && app.scene.asked.k === 'duel', 40)); await step(.6); await shot('duel');
};
