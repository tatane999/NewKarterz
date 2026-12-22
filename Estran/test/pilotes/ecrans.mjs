// titre puis album et fiches
export default async ({ step, shot, ev, page }) => { const vit = async ms => { const t = Date.now(); while (Date.now() - t < ms) { await step(.1, .05); await page.waitForTimeout(30); } };
  await vit(1500); await shot('titre'); };
