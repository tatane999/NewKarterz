export default async ({ step, shot, ev, page }) => { await step(.6, .05); await ev(() => { J.ouvre('reglages'); }); await page.waitForTimeout(500); await step(.3, .05); await shot('reglages'); };
