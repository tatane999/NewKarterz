// Construction : un seul script + ressources. `node build.mjs [--dev]`
import { build } from 'esbuild'; import fs from 'fs'; import path from 'path';
const dev = process.argv.includes('--dev'); const out = 'dist'; fs.mkdirSync(out, { recursive: true });
await build({ entryPoints: ['src/main.js'], bundle: true, format: 'iife', outfile: out + '/jeu.js', minify: !dev, target: ['safari16', 'chrome110'], define: { __DEV__: JSON.stringify(dev) }, logLevel: 'warning', legalComments: 'none' });
if (dev) await build({ entryPoints: ['src/dev/studio.js', 'src/dev/cine.js', 'src/dev/vignettes.js'], bundle: true, format: 'iife', outdir: out, target: ['safari16', 'chrome110'], define: { __DEV__: 'true' }, logLevel: 'warning' });
fs.copyFileSync('src/index.html', out + '/index.html'); fs.writeFileSync(out + '/style.css', ['src/style.css', 'src/ui/ui.css'].filter(f => fs.existsSync(f)).map(f => fs.readFileSync(f, 'utf8')).join('\n'));
if (dev) for (const n of ['studio', 'cine', 'vignettes']) fs.writeFileSync(out + `/${n}.html`, `<!DOCTYPE html><meta charset=utf8><link rel=stylesheet href=style.css><body style="margin:0;background:#000"><canvas id=c style="width:100vw;height:100vh;display:block"></canvas><script src=${n}.js></script>`);
const cp = (a, b) => { for (const f of fs.readdirSync(a, { withFileTypes: true })) { const s = path.join(a, f.name), d = path.join(b, f.name); if (f.isDirectory()) { fs.mkdirSync(d, { recursive: true }); cp(s, d); } else if (!fs.existsSync(d) || fs.statSync(s).mtimeMs > fs.statSync(d).mtimeMs) fs.copyFileSync(s, d); } }; fs.mkdirSync(out + '/a', { recursive: true }); cp('assets', out + '/a');
console.log('ok', (fs.statSync(out + '/jeu.js').size / 1024 | 0) + ' Ko');
