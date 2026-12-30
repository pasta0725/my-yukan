// node render.mjs                全体を書き出す → ../short.mp4
// node render.mjs 0,1.5,20 [w]   その秒だけ小さく描いて ../preview/sheet.png に並べる（w＝1コマの幅、既定270）
import {bundle} from '@remotion/bundler'; import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {execFileSync} from 'child_process'; import fs from 'fs'; import path from 'path'; import os from 'os';
const D = path.dirname(new URL(import.meta.url).pathname); const t0 = Date.now(); const sec = () => ((Date.now() - t0) / 1000).toFixed(0) + '秒';
const exe = [process.env.CHROME, '/opt/pw-browsers/chromium'].find((f) => f && fs.existsSync(f)); const opt = exe ? {browserExecutable: exe} : {};
const serveUrl = await bundle({entryPoint: D + '/src/index.ts', publicDir: D + '/public'}); const composition = await selectComposition({serveUrl, id: 'short', ...opt}); console.log('準備', sec());
const log = (l) => { if (l.type === 'error') console.log('PAGE ERROR', l.text); };
if (process.argv[2]) {
  const ts = process.argv[2].split(',').map(Number), w = +(process.argv[3] || 270), out = D + '/../preview'; fs.rmSync(out, {recursive: true, force: true}); fs.mkdirSync(out, {recursive: true});
  const b = await openBrowser('chrome', opt); let n = 0;
  await Promise.all(Array.from({length: Math.min(4, os.cpus().length)}, async () => { while (n < ts.length) { const i = n++; await renderStill({serveUrl, composition, frame: Math.min(composition.durationInFrames - 1, Math.round(ts[i] * 30)), output: `${out}/${String(i).padStart(3, '0')}.png`, scale: w / 1080, puppeteerInstance: b, onBrowserLog: log, ...opt}); } }));
  await b.close({silent: true}); const cols = Math.min(8, ts.length);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', out + '/%03d.png', '-vf', `tile=${cols}x${Math.ceil(ts.length / cols)}:padding=6`, '-frames:v', '1', out + '/sheet.png']);
} else await renderMedia({serveUrl, composition, codec: 'h264', colorSpace: 'bt709', crf: 18, x264Preset: 'veryfast', jpegQuality: 90, audioBitrate: '192k', concurrency: +(process.env.N || os.cpus().length), outputLocation: D + '/../short.mp4', onBrowserLog: log, ...opt, onProgress: ((l) => ({progress}) => { const p = Math.floor(progress * 10); if (p > l) { l = p; console.log(p * 10 + '%', sec()); } })(0)});
console.log('終わり', sec()); process.exit(0);
