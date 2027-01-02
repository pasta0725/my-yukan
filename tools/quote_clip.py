#!/usr/bin/env python3
"""公式映像の引用（ショート用）：shorts/<名前>/quotes.json のとおりに、元の映像から必要な秒だけを切り出す（音は入れない）。

  python3 tools/quote_clip.py shorts/<名前>/quotes.json [<鍵> …]

quotes.json:
  {"source": "Tesla公式X（2026/12/31）", "credit": "引用：Tesla公式X", "dir": "media/<名前>",
   "clips": {"<場面の鍵>": {"size": [幅, 高さ], "shots": [
      {"src": "a.mp4", "from": 0.0, "len": 2.0, "crop": [[0, 左x, 上y, 幅], [1.5, 左x, 上y, 幅]]}]}}}
  crop は元の映像の幅を 400 とした目盛り（高さは size の比で決まる）。[その shot の中の秒, 左x, 上y, 幅] を並べると、なめらかに動く。
できるもの：shorts/<名前>/vid/<鍵>/0001.jpg…（24コマ/秒）と vid/quotes.js（コマ数と出どころ。_template/quote.js が読む）。
引用の決まり（tools/shorts_rules.md「引用動画」）に合わないところは NG で知らせて、終了コード1で終わる。"""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageStat

FPS, MAXSHOT = 24, 5.0


def at(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = (t - a[0]) / (b[0] - a[0])
            return [p + (q - p) * k for p, q in zip(a[1:], b[1:])]
    return keys[-1][1:]


def main(path):
    q = json.load(open(path)); base = os.path.dirname(path); out = os.path.join(base, "vid"); ng = []
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not q.get("credit", "").startswith("引用："): ng.append("credit は「引用：<出どころ>」にする")
    only = set(sys.argv[2:])   # 鍵を並べると、その場面だけ作り直す

    def make(item):
        key, c = item; W, H = c["size"]; d = os.path.join(out, key); notes = []
        for s in c["shots"]:
            if s["len"] > MAXSHOT: ng.append(f"{key}: 1カットが {s['len']} 秒（{MAXSHOT:.0f}秒まで）")
        if only and key not in only: return key, len(os.listdir(d)), notes
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d); n = 0
        for s in c["shots"]:
            tmp = tempfile.mkdtemp(); prev = None; diff = []
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(s["from"]), "-i", os.path.join(top, q["dir"], s["src"]),
                            "-t", str(s["len"]), "-an", "-r", str(FPS), "-q:v", "2", f"{tmp}/%04d.jpg"], check=True)
            for i, f in enumerate(sorted(os.listdir(tmp))):
                im = Image.open(f"{tmp}/{f}"); u = im.width / 400; x, y, w = at(s["crop"], i / FPS); h = w * H / W
                if w > 400 or h > im.height / u + 0.6: raise SystemExit(f"{key}/{s['src']}: 切り出しが元の映像より大きい（幅 {w} 高さ {h:.0f}）")
                x = min(max(x, 0), 400 - w); y = min(max(y, 0), max(0, im.height / u - h)); n += 1
                if w * u < W * 0.7 and i == 0: notes.append(f"注意 {key}: 元の映像の {w*u:.0f} 画素を {W} に伸ばす（ぼやける）")
                small = im.convert("L").resize((48, 48)); diff.append(ImageStat.Stat(ImageChops.difference(small, prev)).mean[0] if prev else 0); prev = small
                im.crop([round(v * u) for v in (x, y, x + w, y + h)]).resize((W, H), Image.LANCZOS).save(f"{d}/{n:04d}.jpg", quality=90)
            shutil.rmtree(tmp)
            # 元の映像の切り替わりをまたいでいないか（2027-01-02：端に別の場面が1〜2コマ残り、丸印が関係ない絵を指した）
            mid = sorted(diff)[len(diff) // 2]
            for i, v in enumerate(diff):
                if v > 25 and v > 5 * mid:
                    t = i / FPS; edge = t < 0.25 or s["len"] - t < 0.25
                    (ng if edge else notes).append(f"{'' if edge else '注意 '}{key}/{s['src']}: {t:.2f}秒で元の映像が別の場面に替わる" + ("（端なので始まりか長さをずらす）" if edge else "（ねらいどおりか見る）"))
        return key, n, notes

    with ThreadPoolExecutor(4) as ex: done = list(ex.map(make, q["clips"].items()))
    index = {k: n for k, n, _ in done}
    for _, _, notes in done:
        for m in notes: print(m)
    open(os.path.join(out, "quotes.js"), "w").write("window.QUOTES=" + json.dumps({"fps": FPS, "credit": q["credit"], "n": index}, ensure_ascii=False) + ";\n")
    print("引用した長さ:", " ".join(f"{k}={v/FPS:.1f}秒" for k, v in index.items()), f"合計 {sum(index.values())/FPS:.1f}秒")
    for m in ng: print("NG", m)
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
