// 共通の部品：時間・動き・色・りな・吹き出し。動きは全部「今何コマ目か」から計算する（ちらつき防止）
import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, spring, staticFile, useCurrentFrame} from 'remotion';
import '../../../../channel/rina_puppet/index.js';
import '../../../_template/puppet.js';
import plan from './plan.json';
import caps from './captions.json';

export const FPS = 30;
export const FONT = '"Noto Sans CJK JP",sans-serif';
// shorts/_template/pal.js と同じ配色
export const C = {bg0: '#F8FAFD', bg1: '#E3EAF4', card: '#FFFFFF', navy: '#1F2D4C', ink: '#16213A', sub: '#5B6375', acc: '#D64D00', brand: '#337BD0', warn: '#D01C29', bar: '#B7BEC7', num: '#FFA51F'};
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const inOut = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };
export type L = {scene: string; start: number; end: number};
export const LINES = plan.lines as L[];
export const useT = () => useCurrentFrame() / FPS;
export const line = (sc: string) => LINES.find((l) => l.scene === sc)!;
// その場面の中で、言葉 s が言われる時刻（場面の頭からの秒）
export const say = (sc: string, s: string) => {
  const l = line(sc); const c = (caps as any[]).find((x) => x.scene === sc && x.text.includes(s));
  if (!c) throw new Error('字幕にない言葉: ' + sc + ' ' + s);
  return Math.max(0, c.start - l.start);
};
// ばねの動き。u = 場面の頭からの秒、at = 動き始め
export const pop = (u: number, at = 0, damping = 13, stiffness = 170) => u < at ? 0 : spring({frame: (u - at) * FPS, fps: FPS, config: {damping, stiffness, mass: 0.7}});
export const soft = (u: number, at = 0) => pop(u, at, 24, 120);

export const T: React.FC<{x: number; y: number; size: number; fill?: string; anchor?: 'start' | 'middle' | 'end'; children: React.ReactNode; o?: number; w?: number}> = ({x, y, size, fill = C.ink, anchor = 'middle', children, o = 1, w = 900}) => (
  <text x={x} y={y} fontSize={size} fontFamily={FONT} fontWeight={w} fill={fill} textAnchor={anchor} dominantBaseline="central" opacity={o}>{children}</text>
);
export const Tag: React.FC<{x: number; y: number; k: number; text: string; fill?: string; size?: number; rot?: number}> = ({x, y, k, text, fill = C.warn, size = 80, rot = 0}) => {
  if (k <= 0.02) return null; const w = [...text].reduce((a, c) => a + (/[ -~]/.test(c) ? 0.6 : 1), 0) * size + size * 0.9;
  return <g transform={`translate(${x},${y}) rotate(${rot}) scale(${k})`}><rect x={-w / 2} y={-size * 0.78} width={w} height={size * 1.56} rx={size * 0.4} fill={fill} /><T x={0} y={0} size={size} fill="#fff">{text}</T></g>;
};
export const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, ...style}}>{children}</svg>
);

export const Bg: React.FC = () => { // 影やぼかしは使わず軽く
  const t = useT(); const off = (t * 16) % 96;
  return <AbsoluteFill style={{background: `linear-gradient(${C.bg0},${C.bg1})`}}><Svg>
    {Array.from({length: 18}, (_, i) => <line key={i} x1={-200 + off + i * 96} y1={0} x2={-620 + off + i * 96} y2={1920} stroke="rgba(28,47,70,0.045)" strokeWidth={2} />)}
  </Svg></AbsoluteFill>;
};

// 左下の小さいりな（いつもと同じ PNGTuber 方式。口とまばたきだけ動く）
export const Mini: React.FC = () => {
  const t = useT(); const ref = useRef<HTMLCanvasElement>(null); const [h] = useState(() => delayRender('りなの絵')); const [ok, setOk] = useState(false);
  const P = (window as any).Puppet;
  React.useEffect(() => { for (const k of Object.keys(P.assets)) if (k !== 'small_sticker') delete P.assets[k];
    P.load(staticFile('small_sticker.webp').replace('small_sticker.webp', '')).then(() => { setOk(true); continueRender(h); }); }, []);
  useLayoutEffect(() => {
    if (!ok || !ref.current) return; const g = ref.current.getContext('2d')!; g.clearRect(0, 0, 460, 960);
    let i = 0; LINES.forEach((l, k) => { if (l.start <= t) i = k; });
    const m = P.mouthAt((plan.voices as any)[String(i)], t - LINES[i].start);
    P.chibi(g, 62, 20, 599 * 0.56, 1652 * 0.56, t, m, 'small_sticker');
  });
  return <canvas ref={ref} width={460} height={960} style={{position: 'absolute', left: 0, top: 1260}} />;
};

const paint = (s: string, base: string, num: string) => { // 数字だけ色を変える（製品名の中の数字は変えない）
  const m = new Array(s.length).fill(base); let x: RegExpExecArray | null;
  const re = /[0-9][0-9.,万円倍月日分秒%つ年]*/g; while ((x = re.exec(s))) for (let i = x.index; i < x.index + x[0].length; i++) m[i] = num;
  const pr = /[A-Za-z]+[ -]?([0-9][0-9.]*)(?![0-9.,万円倍月日秒%年人台本件回時分])/g; while ((x = pr.exec(s))) for (let i = x.index; i < x.index + x[0].length; i++) m[i] = base;
  return m;
};
const Lines: React.FC<{c: any; x: number; y: number; lh: number; base: string; num: string; edge?: boolean}> = ({c, x, y, lh, base, num, edge}) => {
  const col = paint(c.lines.join(''), base, num); let off = 0;
  return <>{c.lines.map((l: string, i: number) => { const o = off; off += l.length; const yy = y + (i - (c.lines.length - 1) / 2) * c.size * lh;
    return <text key={i} x={x} y={yy} fontSize={c.size} fontFamily={FONT} fontWeight={900} textAnchor="middle" dominantBaseline="central" xmlSpace="preserve"
      {...(edge ? {stroke: '#000', strokeWidth: c.size * 0.14, strokeLinejoin: 'miter' as const, strokeMiterlimit: 2.5, paintOrder: 'stroke'} : {})}>
      {[...l].map((ch, j) => <tspan key={j} fill={col[o + j]}>{ch}</tspan>)}</text>; })}</>;
};
export const Caption: React.FC = () => {
  const t = useT(); let c = (caps as any[])[0]; for (const x of caps as any[]) if (x.start <= t + 1e-6) c = x;
  const u = Math.max(0, t - c.start); const first = c === (caps as any[])[0];
  if (c.kind === 'telop') { const k = first ? 1 : 0.86 + 0.14 * pop(u, 0, 11, 260); return <Svg><g transform={`translate(490,1500) scale(${k})`}><Lines c={c} x={0} y={0} lh={1.18} base="#fff" num={C.num} edge /></g></Svg>; }
  if (c.kind === 'caption') { const k = 0.92 + 0.08 * pop(u, 0, 14, 260); return <Svg><g transform={`translate(540,1330) scale(${k})`}><Lines c={c} x={0} y={0} lh={1.22} base="#fff" num={C.num} edge /></g></Svg>; }
  const [X, Y, W, H] = [400, 1300, 515, 275]; const k = 0.94 + 0.06 * pop(u, 0, 14, 300);
  const d = `M${X + 44},${Y}H${X + W - 44}a44,44 0 0 1 44,44V${Y + H - 44}a44,44 0 0 1 -44,44H${X + 44}a44,44 0 0 1 -44,-44V${Y + 150}L${X - 40},${Y + 122}L${X},${Y + 94}V${Y + 44}a44,44 0 0 1 44,-44Z`; // しっぽも含めて1本の輪郭
  return <Svg><path d={d} transform="translate(0,10)" fill="rgba(28,47,70,0.12)" /><path d={d} fill="#fff" stroke={C.brand} strokeWidth={7} strokeLinejoin="round" />
    <g transform={`translate(${X + W / 2 + 6},${Y + H / 2}) scale(${k})`}><Lines c={c} x={0} y={0} lh={1.22} base={C.ink} num={C.acc} /></g></Svg>;
};
export const BigRina: React.FC<{sc: string; n: number; box: [number, number, number, number]}> = ({sc, n, box}) => {
  const u = useT() - line(sc).start; const f = clamp(Math.floor(u * 30 + 1e-6), 0, n - 1);
  return <Img src={staticFile(`${sc}/${String(f).padStart(4, '0')}.webp`)} style={{position: 'absolute', left: box[0], top: box[1], width: box[2], height: box[3]}} />;
};
