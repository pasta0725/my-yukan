// 縦画面の作り方の試し（2026-12-30 ぱすた「次に作る動画、これに従ってみて」。もとは「YouTubeショート（縦1080x1920）の作り方」の画像）
// How to use: put <script src="../_template/tate.js"></script> as the LAST script of the short's short.html. Take the line out to go back to the old layout.
// It replaces the drawing helpers of short.html (bubble, mini, bg0, caption, bigTelop) and re-fits the diagrams, so scenes are written as before:
//   diagram  y 300-1010, as large as it fits        bubble  x 60-870, y 1050-1325 (above the title area y1350+, left of the buttons x880+)
//   mini Rina lower-left under the bubble           big captions stay above y 1350
//   background: strong pastel, always moving, a clearly different colour at every scene change
(() => {
  const T = { x: 60, y: 1050, w: 810, h: 275, r: 48, fy0: 300, fy1: 1010, tailX: 250, tailY: 1372 };
  const TX = T.w - 70, SIZE = 96, SIZE3 = 70;
  // light enough for navy text and for the orange / blue / red of pal.js; neighbours are far apart in hue
  const BG = [['#CDE9FF', '#A9D6FF'], ['#FFF0B0', '#FFE27A'], ['#FFD9E6', '#FFBDD3'], ['#CFF6DE', '#A9ECC4'], ['#E6DCFF', '#CFC0FF']];
  const sceneNo = () => { let n = 0; for (let i = 1; i <= CURI; i++) if (P.lines[i].scene !== P.lines[i - 1].scene) n++; return n; };
  window.bg0 = function () {
    const [a, b] = BG[sceneNo() % BG.length], t = CURT;
    g.fillStyle = a; g.fillRect(0, 0, W, H);
    g.save(); g.translate(W / 2, 700); g.rotate(t * 0.12); g.fillStyle = b;                       // slow sunburst
    for (let i = 0; i < 12; i++) { const q = i * Math.PI / 6; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(q) * 1700, Math.sin(q) * 1700); g.lineTo(Math.cos(q + 0.26) * 1700, Math.sin(q + 0.26) * 1700); g.closePath(); g.fill(); }
    g.restore();
    g.fillStyle = 'rgba(255,255,255,0.5)';                                                         // dots drifting up
    for (let i = 0; i < 26; i++) { const r = 14 + (i * 37 % 30), sp = 60 + (i * 53 % 90), y = H + 60 - ((t * sp + i * 311) % (H + 120)), x = (i * 197 % W) + 30 * Math.sin(t * 0.9 + i); g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  };
  window.mini = function () { abs(() => { const p = window.Puppet, a = p && p.assets.small_sticker;
    if (a) p.chibi(g, 62, 1345, a.size[0] * 0.56, a.size[1] * 0.56, CURT, mouthNow(), 'small_sticker'); }); };
  // white box + tail as one outline (the tail points down at Rina)
  window.bubblePath = function () { const { x, y, w, h, r, tailX, tailY } = T;
    g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + r, r); g.arcTo(x + w, y + h, x + w - r, y + h, r);
    g.lineTo(tailX + 40, y + h); g.lineTo(tailX, tailY); g.lineTo(tailX - 34, y + h); g.arcTo(x, y + h, x, y + h - r, r); g.arcTo(x, y, x + r, y, r); g.closePath(); };
  window.bubbleLayout = function (s) {
    const lat = (s.match(/[A-Za-z ]/g) || []).length, lines = lat / s.length > 0.6 ? [s] : wrapJa(s, SIZE, TX);
    let size = fitSize(lines, SIZE, TX); if (lines.length === 3) size = Math.min(size, SIZE3); return logWrap('bubble', s, { lines, size }); };
  // every caption pops in large; numbers keep their colour
  window.bubbleText = function (s, k, warn) { abs(() => {
    const { lines, size } = bubbleLayout(s), lh = size * 1.2, cx = T.x + T.w / 2, cy = T.y + T.h / 2, y0 = cy - (lines.length - 1) * lh / 2;
    const z = 0.72 + 0.28 * back(k / 0.2); g.save(); g.translate(cx, cy); g.scale(z, z); g.translate(-cx, -cy);
    const m = marks(s, warn); let off = 0;
    lines.forEach((L, li) => { g.font = `900 ${size}px ${FONT}`; let x = cx - g.measureText(L).width / 2; g.textAlign = 'left'; g.textBaseline = 'middle';
      for (let i = 0; i < L.length; i++) { const q = m[off + i]; g.fillStyle = q === C.capText ? C.ink : q === C.capNum ? '#D64D00' : q; g.fillText(L[i], x, y0 + li * lh); x += g.measureText(L[i]).width; } off += L.length; });
    g.restore(); }); };
  if (window.LAYOUT) window.LAYOUT.bubble = window.bubbleLayout;
  const cap0 = window.caption, tel0 = window.bigTelop;
  window.caption = (s, y, k, warn) => { const y1 = Math.min(y, 1240), z = 1.2; g.save(); g.translate(CX, y1); g.scale(z, z); g.translate(-CX, -y1); cap0(s, y1, k, warn); g.restore(); };   // 20% larger letters
  window.bigTelop = (s, y) => tel0(s, Math.min(Math.max(y, 420), 1200));
  // re-fit the diagrams into the band above the bubble
  window.ready = window.ready.then(() => { if (typeof FIT === 'undefined') return;
    for (const f of Object.values(FIT)) { const [x0, y0, x1, y1] = f.box; f.k = Math.min(1.5, 940 / (x1 - x0), (T.fy1 - T.fy0) / (y1 - y0)); f.tx = W / 2 - f.k * (x0 + x1) / 2; f.ty = (T.fy0 + T.fy1) / 2 - f.k * (y0 + y1) / 2; } });
})();
