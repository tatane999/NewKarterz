// Présentation d'avant-match, une image toutes les 0,55 s
export default async ({ step, shot, ev }) => { for (let i = 0; i < 14; i++) { await step(.55, .05); await shot('p' + String(i).padStart(2, '0')); if (!await ev(() => app.cine.active)) break; } };
