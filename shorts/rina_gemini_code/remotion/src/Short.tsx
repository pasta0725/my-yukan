import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Audio} from '@remotion/media';
import {evolvePath} from '@remotion/paths';
import {noise2D} from '@remotion/noise';
import {Bg, BigRina, C, Caption, LINES, Mini, Svg, T, Tag, clamp, ease, inOut, line, mix, pop, say, soft, useT} from './kit';

type S = {u: number; d: number};
const pic = (f: string) => staticFile(f);
// 結晶（Google公式のキービジュアルから切り抜いたもの）。x,y は中心、h は高さ
const RATIO = {carbon: 820 / 1220, hydrogen: 880 / 1060};
const Gem: React.FC<{k: 'carbon' | 'hydrogen'; x: number; y: number; h: number; red?: boolean; rot?: number; o?: number; seed?: number}> = ({k, x, y, h, red, rot = 0, o = 1, seed = 0}) => {
  const t = useT(); if (o <= 0.01) return null; const w = h * RATIO[k];
  return <Img src={pic(`${k}_${red ? 'red' : 'cut'}.webp`)} style={{position: 'absolute', left: x - w / 2, top: y - h / 2 + Math.sin(t * 1.7 + seed) * h * 0.012, width: w, height: h, opacity: o, transform: `rotate(${rot + Math.sin(t * 1.1 + seed) * 1.6}deg)`}} />;
};
const Fours: React.FC<{n?: number; speed?: number; red?: boolean; seed?: string}> = ({n = 60, speed = 40, red, seed = 'a'}) => { // 公式の絵に散っている小さな「4」。奥行きのある粒として動かす
  const t = useT();
  return <Svg>{Array.from({length: n}, (_, i) => { const z = 0.4 + 0.6 * Math.abs(noise2D(seed + 'z', i * 3.1, 0)); const x = ((noise2D(seed + 'x', i * 7.7, 0) + 1) / 2) * 1080; const y = (((noise2D(seed + 'y', i * 5.3, 0) + 1) / 2) * 1920 - t * speed * z * 2 + 19200) % 1920;
    return <text key={i} x={x} y={y} fontSize={26 * z + 8} fontFamily="monospace" fontWeight={700} fill={red ? '#FFB3B3' : '#fff'} opacity={0.25 + 0.5 * z}>4</text>; })}</Svg>;
};
const Credit: React.FC<{x?: number; y: number; text?: string}> = ({x = 990, y, text = '画像：Google'}) => (
  <Svg><rect x={x - text.length * 23 - 14} y={y - 19} width={text.length * 23 + 28} height={38} rx={19} fill="#fff" opacity={0.85} /><T x={x} y={y} size={23} anchor="end" fill={C.sub} w={700}>{text}</T></Svg>
);

// ---- 0秒：公式の結晶が画面いっぱい → 赤い写しが引きはがされて持ち去られる ----
const Open: React.FC<S> = ({u, d}) => {
  const a = say('open', 'Gemini'), b = say('open', '何者'); const steal = Math.max(0, u - b);
  const k = soft(u, b), go = Math.pow(clamp((steal - 0.55) / 1.1), 2.2); const hit = steal > 0 && steal < 0.5 ? (0.5 - steal) * 2 : 0;
  const shake = hit * 22 * Math.sin(u * 95); const z = mix(1.12, 1, ease(u / 1.2)) + (u > a ? 0.1 * pop(u, a, 16, 120) : 0) - 0.16 * k;
  return <AbsoluteFill style={{overflow: 'hidden'}}>
    <Img src={pic('carbon_bg.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} />
    <AbsoluteFill style={{background: C.warn, opacity: 0.55 * hit + 0.12 * k}} />
    <Fours n={70} speed={40 + 160 * k} red={k > 0.5} />
    <AbsoluteFill style={{transform: `translate(${shake}px,0) scale(${z})`, transformOrigin: '540px 760px'}}>
      <Gem k="carbon" x={mix(540, 400, k)} y={770} h={1180} />
      {u >= b && [3, 2, 1, 0].map((j) => <Gem key={j} k="carbon" red x={mix(540, 720, k) + Math.max(0, go - j * 0.05) * 1100} y={770 - Math.max(0, go - j * 0.05) * 330} h={1180 * mix(1, 0.86, k)} rot={k * 9 + go * 16} o={(j ? 0.2 : 0.96) * (j && go < 0.02 ? 0 : 1)} />)}
    </AbsoluteFill>
    <Credit y={1322} x={1000} />
  </AbsoluteFill>;
};

// ---- 12月のカレンダー。24日と25日が赤くなる ----
const Snow: React.FC = () => { const t = useT(); return <Svg>{Array.from({length: 34}, (_, i) => { const x = ((noise2D('sx', i * 9.1, 0) + 1) / 2) * 1000 + 40 + Math.sin(t * 1.3 + i) * 22; const y = 290 + ((((noise2D('sy', i * 4.7, 0) + 1) / 2) * 1000 + t * (70 + (i % 5) * 28)) % 1000); return <circle key={i} cx={x} cy={y} r={5 + (i % 4) * 2.5} fill="#A9C7EA" opacity={0.75 * clamp((1290 - y) / 80)} />; })}</Svg>; };
const Tease: React.FC<S> = ({u}) => {
  const t1 = say('tease', 'イブ'), t2 = say('tease', '当日'); const cx = (i: number) => 172 + i * 122.6, cy = (r: number) => 575 + r * 128;
  const k1 = pop(u, t1), k2 = pop(u, t2); const zoom = 1 + 0.1 * inOut((u - t1) / 0.6);
  return <><Snow /><AbsoluteFill style={{transform: `scale(${zoom})`, transformOrigin: '600px 960px'}}><Svg>
    <g transform={`translate(540,760) rotate(${mix(-5, 0, soft(u))}) scale(${0.85 + 0.15 * pop(u, -0.05)}) translate(-540,-760)`}>
      <rect x={90} y={340} width={900} height={880} rx={44} fill="#fff" /><path d="M90,384a44,44 0 0 1 44,-44H946a44,44 0 0 1 44,44V480H90Z" fill={C.brand} /><T x={540} y={412} size={74} fill="#fff">12月</T>
      {Array.from({length: 31}, (_, i) => { const n = i + 1, p = i + 2, x = cx(p % 7), y = cy(Math.floor(p / 7)); const k = n === 24 ? k1 : n === 25 ? k2 : 0; const o = clamp((u + 0.1 - i * 0.012) / 0.12);
        return <g key={n} opacity={o} transform={`translate(${x},${y})`}>{k > 0 && <circle r={59 * k} fill={C.warn} />}<T x={0} y={2} size={k > 0 ? mix(56, 74, k) : 56} fill={k > 0.4 ? '#fff' : C.ink} o={k > 0 ? 1 : mix(1, 0.4, inOut((u - t1) / 0.5))} w={k > 0 ? 900 : 700}>{n}</T></g>; })}
    </g></Svg></AbsoluteFill></>;
};

const Hook: React.FC<S> = ({u}) => <AbsoluteFill style={{overflow: 'hidden'}}>
  <Img src={pic('hydrogen_bg.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} /><Fours n={50} speed={60} seed="h" />
  <div style={{position: 'absolute', inset: 0, transform: `translateX(${-u * 26}px)`}}><Gem k="hydrogen" x={190} y={620} h={900} /><Gem k="carbon" x={940} y={640} h={980} seed={2} /></div>
  <AbsoluteFill style={{background: 'rgba(8,16,40,0.34)'}} /><BigRina sc="hook" n={64} box={[-90, 298, 1260, 2240]} /></AbsoluteFill>;

// ---- 発表 → 試験用クラウド → 侵入 → 写し → 量は不明。ひとつの舞台の中をカメラが動く ----
const CLOUD = 'M250,1010 C120,1010 90,850 210,800 C170,640 330,560 430,630 C480,470 720,470 760,630 C890,570 1010,690 950,810 C1040,870 990,1010 860,1010 Z';
const Thief: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => <g transform={`translate(${x},${y}) scale(${s})`}>
  <path d="M-120,150C-120,40 -78,20 -66,-6C-92,-110 -40,-160 0,-160C40,-160 92,-110 66,-6C78,20 120,40 120,150Z" fill="#7A101A" /><path d="M-46,-20C-58,-92 -28,-116 0,-116C28,-116 58,-92 46,-20C24,18 -24,18 -46,-20Z" fill="#16060A" />
  <circle cx={-19} cy={-48} r={9} fill="#fff" /><circle cx={19} cy={-48} r={9} fill="#fff" /></g>;
const Stage: React.FC = () => {
  const t = useT(); const s = (sc: string, w: string) => line(sc).start + say(sc, w);
  const A = line('where').start, tEnv = s('where', '狙われた'), tCl = s('where', '試験用'), H = line('how').start, tId = s('how', '認証'), tHit = s('how', '弱点') + 0.55, tIn = s('how', '入り込'), W = line('what').start, tH = s('what', 'Hydrogen'), tC = s('what', 'Carbon'), tCopy = s('what', 'モデル') + 0.2, tUt = s('what', '写し'), Q = line('unknown').start, tQ = s('unknown', 'どれだけ'), tN = s('unknown', '明らか'), E = line('unknown').end;
  if (t < A - 0.01 || t > E + 0.25) return null;
  const e = inOut((t - tEnv) / 0.7), w = inOut((t - W) / 0.7), q = inOut((t - Q) / 0.6); const hit = clamp(1 - (t - tHit) / 0.5) * (t > tHit ? 1 : 0);
  const enter = soft(t, A - 0.22), out = inOut((t - E) / 0.2);
  // カメラ：発表の文字 → 雲（少し引いて侵入者も入れる）→ 結晶に寄る
  const cam = `translate(${540 + Math.sin(t * 90) * hit * 14}px,785px) scale(${mix(mix(0.35, 0.97, e), 1.0, w)}) translate(${-540}px,-785px)`;
  const gx = {h: mix(380, 320, w), c: mix(710, 760, w)}, gh = mix(330, 480, w), gy = mix(790, 700, w);
  const hk = 1 + 0.12 * pop(t, tH, 9) - 0.12 * soft(t, tH + 0.6), ck = 1 + 0.12 * pop(t, tC, 9) - 0.12 * soft(t, tC + 0.6);
  const cp = soft(t, tCopy), away = q; const inn = inOut((t - tIn) / 0.7), thiefIn = soft(t, H);
  return <div style={{position: 'absolute', left: 70, top: 300, width: 940, height: 960, borderRadius: 48, overflow: 'hidden', transform: `translate(${-1100 * out}px,${mix(120, 0, enter)}px)`, opacity: clamp(enter * 1.5)}}>
    <div style={{position: 'absolute', left: -70, top: -300, width: 1080, height: 1920}}>
      <Img src={pic('carbon_bg.jpg')} style={{position: 'absolute', width: 1080, height: 1920, transform: `scale(${1.25 + e * 0.1}) translateY(${-e * 60}px)`}} />
      <AbsoluteFill style={{background: '#0A1430', opacity: 0.25 + 0.25 * q}} /><AbsoluteFill style={{background: C.warn, opacity: 0.5 * hit}} /><Fours n={46} speed={24} seed="s" />
      {e < 1 && <AbsoluteFill style={{opacity: 1 - e * 1.6, transform: `scale(${1 + e * 0.9})`, transformOrigin: '540px 760px'}}><Svg>
        <g transform={`translate(540,540) scale(${pop(t, A)})`}><T x={0} y={0} size={104} fill="#fff">Googleが発表</T></g>
        <g transform={`translate(540,850) scale(${pop(t, s('where', '12月'))})`}><T x={0} y={0} size={330} fill={C.num}>12/29</T></g></Svg></AbsoluteFill>}
      {e > 0 && <div style={{position: 'absolute', width: 1080, height: 1920, transformOrigin: '0 0', transform: cam, opacity: clamp(e * 2) * (1 - q)}}>
        <Svg style={{overflow: 'visible', opacity: 1 - w}}><path d={CLOUD} fill="rgba(120,190,255,0.22)" stroke="#fff" strokeWidth={12} {...(evolvePath(clamp((t - tEnv - 0.1) / 0.9), CLOUD) as any)} /></Svg>
        {[0, 1].map((j) => { const n = j ? 'carbon' : 'hydrogen'; const x = j ? gx.c : gx.h; return <Gem key={'r' + n} k={n as any} red x={x + cp * 62} y={gy - cp * 135} h={gh * 0.94} rot={cp * 12} o={cp * 0.95 * w} seed={j * 2} />; })}
        <Gem k="hydrogen" x={gx.h} y={gy} h={gh * hk * pop(t, tEnv + 0.35)} /><Gem k="carbon" x={gx.c} y={gy} h={gh * ck * pop(t, tEnv + 0.5)} seed={2} />
        <Svg style={{overflow: 'visible'}}>
          <g opacity={1 - w}><g opacity={1 - clamp((t - H) / 0.3)}><Tag x={540} y={1130} k={pop(t, tCl)} text="試験用クラウド" fill={C.brand} size={84} /></g>
            <g transform={`translate(${540 + hit * 26},1065) rotate(${hit * 12}) scale(${1.12 * pop(t, tId) * (1 - inn)})`}>
              <rect x={-165} y={-105} width={330} height={210} rx={26} fill="#fff" stroke={t > tHit ? C.warn : C.brand} strokeWidth={10} /><circle cx={-92} cy={-24} r={30} fill={C.brand} /><path d="M-142,58a50,46 0 0 1 100,0Z" fill={C.brand} /><T x={58} y={-24} size={48}>社員の</T><T x={58} y={36} size={48}>認証</T>
              {t > tHit && <path d="M-22,-105L-50,-52L-18,-6L-52,46L-28,105" fill="none" stroke={C.warn} strokeWidth={13} strokeLinejoin="round" />}</g>
            {t > H - 0.1 && <Thief x={mix(mix(-160, 205, thiefIn) + 90 * pop(t, tHit - 0.12, 9) , 545, inn)} y={mix(1130, 860, inn)} s={mix(1.0, 1.35, inn)} />}</g>
          <g opacity={w}><g transform={`translate(${gx.h},1035) scale(${pop(t, tH)})`}><T x={0} y={0} size={78} fill="#fff">Hydrogen</T></g><g transform={`translate(${gx.c},1035) scale(${pop(t, tC)})`}><T x={0} y={0} size={78} fill="#fff">Carbon</T></g>
            <Tag x={540} y={1170} k={pop(t, tUt)} text="コードの写し" size={84} rot={-3} /></g>
        </Svg></div>}
      {q > 0 && <Svg style={{opacity: q}}>{/* 量は分からない：目盛りが止まらない */}
        <T x={540} y={400} size={84} fill="#fff">盗まれた量</T>
        {Array.from({length: 7}, (_, i) => { const v = clamp(0.5 + 0.55 * noise2D('g' + i, t * 1.9, 0), 0.08, 1); const h = 480 * v * soft(t, tQ - 0.2 + i * 0.05); return <rect key={i} x={170 + i * 110} y={1010 - h} width={80} height={h} rx={18} fill="#FF6B74" opacity={0.55} />; })}
        <g transform={`translate(540,745) rotate(${Math.sin(t * 5) * 5}) scale(${pop(t, tQ, 9)})`}><T x={0} y={0} size={430} fill="#fff">？</T></g>
        <Tag x={540} y={1140} k={pop(t, tN)} text="非公表" size={116} rot={-3} /></Svg>}
      {t < Q && t > W && <Credit y={1232} x={985} />}
    </div></div>;
};

// ---- 利用者のデータは無事 ----
const SHIELD = 'M540,350C640,430 760,460 870,460C880,800 790,1040 540,1180C290,1040 200,800 210,460C320,460 440,430 540,350Z';
const Users: React.FC<S> = ({u}) => { const t1 = say('users', '不正'), t2 = say('users', 'ない'); const k = pop(u); const ck = evolvePath(ease((u - t2) / 0.35), 'M395,780L505,890L700,650');
  return <Svg><g transform={`translate(540,765) scale(${k * (1 + 0.05 * pop(u, t2, 8) - 0.05 * soft(u, t2 + 0.3))}) translate(-540,-765)`}><path d={SHIELD} fill={C.brand} /><path d={SHIELD} fill="#fff" opacity={0.14} transform="translate(540,0) scale(0.5,1)" />
    {[-1, 0, 1].map((j) => { const a = pop(u, 0.15 + (j + 1) * 0.12), o = 1 - clamp((u - t2) / 0.2); return <g key={j} opacity={o} transform={`translate(${540 + j * 190},${j ? 720 : 760}) scale(${a * (j ? 0.95 : 1.25)})`}><circle cy={-66} r={48} fill="#fff" /><path d="M-86,84C-86,-10 86,-10 86,84Z" fill="#fff" /></g>; })}
    <path d="M395,780L505,890L700,650" fill="none" stroke="#fff" strokeWidth={64} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={ck.strokeDasharray} strokeDashoffset={ck.strokeDashoffset} opacity={u > t2 ? 1 : 0} /></g>
    {u > t1 && [0, 1, 2].map((i) => { const f = ((u - t1) * 1.5 + i / 3) % 1; const s = i % 2 ? 1 : -1; const x = 540 + s * mix(470, 345, Math.min(1, f * 1.7)), o = f < 0.6 ? 1 : 1 - (f - 0.6) / 0.4; return <g key={i} opacity={o * (1 - clamp((u - t2) / 0.3))}><circle cx={x + (f > 0.6 ? s * (f - 0.6) * 160 : 0)} cy={560 + i * 150} r={26} fill={C.warn} /></g>; })}
    <Tag x={540} y={1175} k={pop(u, t2 + 0.1)} text="見られた形跡なし" fill={C.brand} size={80} /></Svg>; };

// ---- いつもどおり動いている ----
const Normal: React.FC<S> = ({u}) => { const t1 = say('normal', 'いつも'), t2 = say('normal', '特に'); const typed = 'いつもどおり'.slice(0, Math.floor(clamp((u - t1) / 0.7) * 6 + 0.01));
  return <Svg><g transform={`translate(540,${mix(1500, 760, soft(u, -0.05))}) rotate(${mix(8, 0, soft(u))})`}>
    <rect x={-300} y={-450} width={600} height={900} rx={84} fill={C.navy} /><rect x={-268} y={-418} width={536} height={836} rx={58} fill="#F4F8FE" />
    <g transform={`translate(0,-300) rotate(${u * 40}) scale(${1 + 0.06 * Math.sin(u * 6)})`}><path d="M0,-74C8,-22 22,-8 74,0C22,8 8,22 0,74C-8,22 -22,8 -74,0C-22,-8 -8,-22 0,-74Z" fill={C.brand} /></g>
    <g transform={`scale(${pop(u, 0.12)})`}><rect x={-30} y={-170} width={260} height={96} rx={42} fill={C.brand} />{[0, 1, 2].map((i) => <circle key={i} cx={40 + i * 60} cy={-122 - Math.max(0, Math.sin(u * 7 - i)) * 12} r={13} fill="#fff" />)}</g>
    {u > t1 && <><rect x={-238} y={-30} width={476} height={150} rx={48} fill="#fff" stroke={C.bar} strokeWidth={5} /><T x={0} y={46} size={70}>{typed}</T></>}
    {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => { const h = 24 + 120 * Math.abs(Math.sin(u * 5 + i * 0.7)) * (0.5 + 0.5 * Math.abs(noise2D('w', i, u * 2))); return <rect key={i} x={-225 + i * 41} y={270 - h / 2} width={22} height={h} rx={11} fill={C.brand} opacity={0.75} />; })}</g>
    <Tag x={540} y={1190} k={pop(u, t2)} text="今すぐすることなし" fill={C.brand} size={80} /></Svg>; };

// ---- ほかのAI企業も狙われている ----
const Others: React.FC<S> = ({u}) => { const t1 = say('others', '狙う'), t2 = say('others', 'ほか'), t3 = say('others', '何件'); const N: [number, number, string][] = [[540, 760, 'Google'], [290, 520, ''], [790, 520, ''], [290, 1000, ''], [790, 1000, '']]; const z = mix(1.5, 1, inOut((u - t2) / 0.6));
  const AR: [number, number, number, number, number][] = [[540, 400, 0, t1, 0], [260, 760, 0, t1 + 0.3, 0], [820, 760, 0, t1 + 0.5, 0], [80, 310, 1, t2 + 0.4, 1], [1000, 310, 2, t2 + 0.65, 2], [80, 1210, 3, t3, 3], [1000, 1210, 4, t3 + 0.2, 4]];
  return <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: '540px 760px'}}><Svg style={{overflow: 'visible'}}>
    {N.map(([x, y, s], i) => { const hit = AR.reduce((a, r) => (r[4] === i && u > r[3] + 0.3 ? Math.max(a, 1 - (u - r[3] - 0.3) / 0.4) : a), 0); return <g key={i} transform={`translate(${x + Math.sin(u * 80) * hit * 8},${y}) scale(${pop(u, i ? t2 + i * 0.06 : 0)})`}>
      <path d="M0,-150L130,-75V75L0,150L-130,75V-75Z" fill={i ? C.navy : C.brand} stroke={hit > 0 ? C.warn : 'none'} strokeWidth={14} strokeLinejoin="round" />{s ? <T x={0} y={0} size={62} fill="#fff">{s}</T> : <g fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round"><rect x={-44} y={-44} width={88} height={88} rx={14} /><rect x={-14} y={-14} width={28} height={28} rx={5} fill="#fff" />{[-26, 0, 26].map((q) => <path key={q} d={`M${q},-46V-68M${q},46V68M-46,${q}H-68M46,${q}H68`} />)}</g>}</g>; })}
    {AR.map(([x, y, n, at], i) => { if (u < at) return null; const [nx, ny] = N[n]; const a = Math.atan2(ny - y, nx - x), D = Math.hypot(nx - x, ny - y) - 172; const f = ease((u - at) / 0.32); return <g key={i} transform={`translate(${x},${y}) rotate(${(a * 180) / Math.PI})`}><line x1={0} y1={0} x2={Math.max(1, D * f - 26)} y2={0} stroke={C.warn} strokeWidth={20} strokeLinecap="round" /><path d={`M${D * f - 34},-32L${D * f + 16},0L${D * f - 34},32Z`} fill={C.warn} /></g>; })}
  </Svg></AbsoluteFill>; };

// ---- 親会社の株が1.6%下がった ----
const Stock: React.FC<S> = ({u}) => { const t1 = say('stock', 'アルファ'), t2 = say('stock', '1.6') + 0.48; const k = inOut((u - t2 + 0.1) / 0.75), v = (1.6 * k).toFixed(1); const y = mix(560, 900, k);
  return <Svg><g transform={`translate(540,425) scale(${pop(u, t1)})`}><T x={0} y={0} size={82}>アルファベット株</T></g>
    <line x1={130} y1={560} x2={950} y2={560} stroke={C.bar} strokeWidth={8} strokeDasharray="8 24" strokeLinecap="round" opacity={soft(u, 0.1)} />
    <g opacity={u > t2 - 0.12 ? 1 : 0} transform="translate(270,0)"><rect x={-62} y={560} width={124} height={Math.max(1, y - 560)} fill={C.warn} /><path d={`M-130,${y - 4}H130L0,${y + 150}Z`} fill={C.warn} transform={`translate(0,${u < t2 ? Math.sin(u * 6) * 10 : 0})`} /></g>
    {u < t2 && <path d={`M130,560H${mix(130, 900, inOut((u - 0.2) / 1.6))}`} stroke={C.brand} strokeWidth={20} strokeLinecap="round" />}
    <g transform={`translate(675,790) scale(${pop(u, t2 - 0.05, 10)})`}><T x={0} y={0} size={205} fill={C.warn}>{`-${v}%`}</T></g>
    <g transform={`translate(540,1160) scale(${pop(u)})`}><T x={0} y={0} size={70} fill={C.sub}>発表の日（12/29）</T></g></Svg>; };

// ---- 締め：0秒の結晶に戻る ----
const Verdict: React.FC<S> = ({u, d}) => { const t1 = say('verdict', 'Gemini'); const k = soft(u, t1);
  return <AbsoluteFill style={{overflow: 'hidden'}}><Img src={pic('carbon_bg.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} /><Fours n={70} speed={40} />
    <div style={{position: 'absolute', inset: 0, transform: `scale(${1 + 0.06 * (u / d)})`, transformOrigin: '540px 700px'}}><Gem k="carbon" x={mix(540, 300, k)} y={640} h={980} /><Gem k="carbon" red x={mix(540, 800, k)} y={620} h={900} rot={k * 9} o={k} /></div>
    <AbsoluteFill style={{background: 'rgba(8,16,40,0.18)'}} /><BigRina sc="verdict" n={VN} box={[18, 560, 1044, 1856]} /></AbsoluteFill>; };
export const VN = 142;

const LIGHT: Record<string, React.FC<S>> = {tease: Tease, users: Users, normal: Normal, others: Others, stock: Stock};
const FULL: Record<string, React.FC<S>> = {open: Open, hook: Hook, verdict: Verdict};
export const Short: React.FC = () => {
  const t = useT(); let i = 0; LINES.forEach((l, k) => { if (l.start <= t + 1e-6) i = k; }); const L = LINES[i];
  const start = i ? L.start : 0, next = LINES[i + 1]?.start ?? L.end; const u = t - start, d = next - start; const F = FULL[L.scene];
  // 前の場面は0.2秒で左へ流れ、次の場面がその上に入る（声の長さは変えない）
  const prev = LINES[i - 1]; const pu = t - (prev?.start ?? 0); const Pv = prev && LIGHT[prev.scene]; const x = inOut(u / 0.2);
  return <AbsoluteFill style={{background: C.bg0}}>
    {F ? <F u={u} d={d} /> : <><Bg />
      {Pv && u < 0.2 && <AbsoluteFill style={{transform: `translateX(${-1100 * x}px)`}}><Pv u={pu} d={L.start - prev.start} /></AbsoluteFill>}
      <Stage />{LIGHT[L.scene] && React.createElement(LIGHT[L.scene], {u, d})}<Mini /></>}
    <Caption /><Audio src={staticFile('audio.wav')} />
  </AbsoluteFill>;
};
