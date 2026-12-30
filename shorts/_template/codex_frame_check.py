"""Screen check of a finished Short by ChatGPT (Codex), used by .github/workflows/codex-frame-check.yml (2026-11-14, user's
request: save Claude's quota, keep the quality). Replaces the Claude Sonnet sub-agent that looked at a 1-frame-per-second
contact sheet; that sub-agent stays as the fallback when this says FAILED.

  python3 codex_frame_check.py prep <video.mp4> <workdir> [--script spec.json|lines.json|.srt|.txt] [--plan plan.js] [--thumb thumb.jpg]
      makes <workdir>/frames (full size, 1 per second), <workdir>/sheets (what Codex is shown), prompt.txt and schema.json
  python3 codex_frame_check.py report <workdir> <name> <out.md>
      reads <workdir>/last.json (Codex's answer) and writes the report; exit 0 = OK, 1 = LOOK, 2 = FAILED

Sheets: "all_*" = every second (3x2, with the YouTube cut lines drawn), "tel_*" = the caption area of every caption chunk
at full size (taken at the middle of each chunk from plan.js, else every 0.5 s), "thumb" = thumbnail full + 168 px wide."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT = next((f for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"] if os.path.exists(f)), None)


def font(n):
    return ImageFont.truetype(FONT, n) if FONT else ImageFont.load_default()


def label(im, s, n=30):
    d = ImageDraw.Draw(im); f = font(n); b = d.textbbox((0, 0), s, font=f)
    d.rectangle((0, 0, b[2] + 16, b[3] + 12), fill=(0, 0, 0)); d.text((8, 4), s, font=f, fill=(255, 255, 0))
    return im


def mmss(t):
    return f"{int(t) // 60}:{t - int(t) // 60 * 60:04.1f}"


def grab(video, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", out], check=True)
    return os.path.exists(out)


def duration(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True)
    return float(r.stdout.strip())


def plan_of(path):
    if not path or not os.path.exists(path): return None
    s = open(path, encoding="utf-8").read()
    m = re.search(r"=\s*(\{.*\})\s*;?\s*$", s, re.S)
    try: return json.loads(m.group(1)) if m else None
    except Exception: return None


def script_text(path):
    if not path or not os.path.exists(path): return ""
    s = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        try:
            d = json.loads(s); L = d.get("lines", d) if isinstance(d, dict) else d
            return "\n".join(f"- {x.get('show') or x.get('text') or x.get('say', '')}" for x in L if isinstance(x, dict)).replace("{SEC}", "（秒数）")
        except Exception: pass
    if path.endswith(".srt"):
        return "\n".join(l for l in s.splitlines() if l.strip() and not l.strip().isdigit() and "-->" not in l)
    return s[:6000]


def grid(tiles, cols, tw, th, out):
    rows = (len(tiles) + cols - 1) // cols; gap = 12
    sheet = Image.new("RGB", (cols * tw + (cols - 1) * gap, rows * th + (rows - 1) * gap), (90, 90, 90))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * (tw + gap), (i // cols) * (th + gap)))
    sheet.save(out)


def guides(im):
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.rectangle((0, 180, W, 280), fill=(255, 0, 255, 60))                 # search icon band
    d.rectangle((0, 0, 50, H), fill=(255, 0, 255, 60)); d.rectangle((W - 50, 0, W, H), fill=(255, 0, 255, 60))  # cut sides
    return Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")


def prep(video, wd, script=None, plan=None, thumb=None):
    for d in ("frames", "sheets"): os.makedirs(os.path.join(wd, d), exist_ok=True)
    T = duration(video); n = int(T)
    # 1 frame per second, full size (Codex may open them with its image viewer to look closer)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", "fps=1", "-start_number", "0", os.path.join(wd, "frames", "t_%03d.png")], check=True)
    secs = sorted(int(f[2:5]) for f in os.listdir(os.path.join(wd, "frames")) if f.startswith("t_"))
    tw, th = 480, 853
    for k in range(0, len(secs), 6):
        tiles = [label(guides(Image.open(os.path.join(wd, "frames", f"t_{s:03d}.png"))).resize((tw, th)), mmss(s), 34) for s in secs[k:k + 6]]
        grid(tiles, 3, tw, th, os.path.join(wd, "sheets", f"all_{k // 6 + 1:02d}.png"))
    # the caption area, full size, once per caption chunk
    P = plan_of(plan); tel = []
    if P and P.get("tel"): tel = [((x["start"] + x["end"]) / 2, x.get("text", "")) for x in P["tel"]]
    else: tel = [(t / 2 + 0.25, "") for t in range(int(T * 2))]
    crops = []
    # tate.js (2026-12-30 trial layout) puts the bubble higher (y1050-1325): crop there, or the caption check would see an empty strip
    page = os.path.join(os.path.dirname(os.path.abspath(plan)), "short.html") if plan else ""
    cy = 1010 if page and os.path.exists(page) and "_template/tate.js" in open(page, encoding="utf-8").read() else 1230
    for i, (t, _) in enumerate(tel):
        f = os.path.join(wd, "frames", f"c_{i:03d}.png")
        if t < T and grab(video, t, f): crops.append((i, t, Image.open(f).crop((40, cy, 1040, cy + 450))))
    for k in range(0, len(crops), 8):
        grid([label(im.copy(), f"#{i} {mmss(t)}", 28) for i, t, im in crops[k:k + 8]], 2, 1000, 450, os.path.join(wd, "sheets", f"tel_{k // 8 + 1:02d}.png"))
    # 2026-11-18: the first sentence is shown chunk by chunk as the giant caption (bigTelop), so a crop there shows only a part
    hook_end = (P["lines"][0].get("end", 0) if P and P.get("lines") else 0) or 4.5
    json.dump([{"n": i, "t": t, "text": tel[i][1], "hook": t <= hook_end + 0.2} for i, t, _ in crops], open(os.path.join(wd, "captions.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if thumb and os.path.exists(thumb):
        im = Image.open(thumb).convert("RGB"); small = im.resize((168, round(im.height * 168 / im.width)))
        big = im.resize((900, round(im.height * 900 / im.width)))
        sheet = Image.new("RGB", (900 + 40 + 168, max(big.height, small.height)), (255, 255, 255))
        sheet.paste(big, (0, 0)); sheet.paste(small, (940, 0)); sheet.save(os.path.join(wd, "sheets", "thumb.png"))
        # 2026-11-16 (measured on the user's phone screenshot): the channel's Shorts grid cuts only ~3% at the top and bottom, no sides;
        # a "..." menu button sits in the top-right corner. Show that view, and the text safe box on the full image.
        W, H = im.size; cut = round(H * 0.03); ch = H - 2 * cut; top = cut
        crop = im.crop((0, top, W, top + ch)).resize((600, round(ch * 600 / W)))
        dc = ImageDraw.Draw(crop); s6 = 600 / W
        bx, by = 985 * W / 1080, 200 * H / 1920 - cut   # the "..." button
        dc.ellipse([(bx - 30) * s6, (by - 20) * s6, (bx + 30) * s6, (by + 20) * s6], fill=(40, 40, 40))
        boxed = im.copy(); d = ImageDraw.Draw(boxed); sx, sy = W / 1080, H / 1920
        d.rectangle([30 * sx, 90 * sy, 1050 * sx, 1830 * sy], outline=(255, 0, 160), width=max(4, round(6 * sx)))
        d.rectangle([930 * sx, 90 * sy, 1050 * sx, 240 * sy], outline=(255, 0, 160), width=max(3, round(4 * sx)))   # the "..." button
        boxed = boxed.resize((600, round(H * 600 / W)))
        s2 = Image.new("RGB", (600 + 40 + 600, max(crop.height, boxed.height)), (255, 255, 255))
        s2.paste(crop, (0, 0)); s2.paste(boxed, (640, 0)); s2.save(os.path.join(wd, "sheets", "thumb_crop.png"))
    tel_list = "\n".join(f"- #{i} {mmss(t)} {s}" for i, (t, s) in enumerate(tel) if s)
    prompt = PROMPT.format(hook=f"{hook_end:.1f}", T=f"{T:.1f}", script=script_text(script) or "（台本なし）", tel=tel_list or "（予定の字幕一覧なし）",
                           thumb="あり（thumb.png：左が原寸に近い大きさ、右が幅168pxに縮めたもの）" if thumb and os.path.exists(thumb) else "なし")
    open(os.path.join(wd, "prompt.txt"), "w", encoding="utf-8").write(prompt)
    json.dump(SCHEMA, open(os.path.join(wd, "schema.json"), "w"), ensure_ascii=False)
    print("sheets:", " ".join(sorted(os.listdir(os.path.join(wd, "sheets")))))


PROMPT = """あなたは YouTube ショート動画（縦 1080x1920、長さ {T} 秒、日本語）の最終の画面チェック係です。作った人とは別の目で、投稿前に見落としを探してください。
添付画像:
- all_XX.png：1秒ごとの全画面（左上の黄色い字が動画の時刻 分:秒）。ピンクの帯は YouTube の画面で隠れる所（左右の端 50px、上の y180〜280 は検索の虫眼鏡）。帯そのものは動画にはありません。
- tel_XX.png：吹き出し・字幕の部分を原寸で切り出したもの（字幕の切り替えごとに1枚、左上が #番号 と時刻）。誤字・改行はこちらで細かく見る。
- thumb.png：サムネイル（{thumb}）。
- thumb_crop.png（サムネがあるとき）：左＝チャンネルの一覧での見え方（上下の端が少し切れ、右上に「…」のボタン＝灰色の丸）、右＝全体にピンクの枠（文字と顔を入れる安全域。右上の小さい枠は「…」の場所で文字を置かない）。一覧の形で文字が1文字でも欠けている・灰色の丸に重なる、文字や顔がピンクの枠の上下からはみ出している（左右は切れないので、文字が左右の端近くまであってよい。2026-11-18 ユーザー）、2段目の文字が横幅の8割に届かず左右が大きく空いている、オレンジや黄色の背景に黄色の文字で馴染んでいる、のどれかなら what を「サムネ」にして LOOK にする。
同じフォルダの frames/ に原寸のコマ（t_秒.png、c_番号.png）があります。怪しい所は画像を開く道具で拡大して確かめてよい。ファイルは変更しないこと。

点検する項目（1つでも当てはまれば LOOK）:
1. 空の吹き出し：白い吹き出しが出ているのに中に文字がない（出始め・消え際の一瞬のコマでも、中身が無ければ書く）。
2. 改行：吹き出し・字幕の行頭が助詞（は が を に で と も の へ や から まで より）・小さい字（ゃ ゅ ょ っ ャ ュ ョ ッ ー 、。）・助動詞の「た」「だ」（「〜した」「〜だ」の切れ端。例：「調べ／たあと」）で始まる。「ただし」「ただ」「だから」「たとえば」のような言葉の頭が行頭にあるのは問題ない（例：1行目「ただし電力は」は正しい）。「」の中で改行。数字の途中・数字と単位の間（例：「259億／キロ」「6万／1000キロ」）・カタカナ語・英単語・ひらがなの単語の途中で改行。3文字未満しかない行（例：「Codexに／登場」）。
3. はみ出し：文字がカード・吹き出し・アイコン（カレンダー等）の枠から出ている、他の文字や絵と重なって読めない、画面の端で切れている。
4. YouTube の画面との重なり：文字・数字・人や りなの顔がピンクの帯（左右の端、上の y180〜280）に入っている。背景に敷いた写真・映像（公式の画像など）や りなの髪・体が帯に入るのは問題ない（2026-11-18：背景の写真の端を毎回指摘していた）。
5. 誤字（0〜{hook}秒の画面中央の特大テロップは、最初の一文を0.5〜1秒ごとに区切って出す作り。区切りの一部だけが見えるのは正しいので書かない）：画面の文字を下の「台本」「予定の字幕」と比べ、違う漢字（例：疑う→擬う）、抜けた字・余計な字、変換の誤り、数字の違いがないか。台本と言い回しが少し違うだけで意味も字も正しいものは問題なし。
6. サムネイル（ある場合）：誤字、幅168pxでも主な文字が読めるか。
7. 情報の詰め込み（2026-11-17）：1つのコマに、吹き出しの字幕を除いて文字の塊が4つ以上ある（見出し・カードのラベル・札などを1つずつ数える。出典の小さな札「画像：○○」「動画：○○」と、公式の写真・映像の中に元からある文字は数えない）、同じ言葉が見出しとカードで繰り返されている、小さな部品をたくさん並べた図で何を見ればよいか分からない。what を「詰め込み」にして、何秒の場面かと、減らす案（残す1つ）を書く。
8. 吹き出しの形（2026-11-26）：りなの字幕も図の中の人のセリフも、枠の線がしっぽの付け根を横切っていないか、しっぽの先が顔から離れて何もない所を指していないかを見る。話者名は図の中でセリフを言う人だけに必要。りなの字幕は名前がなくてよい。問題があれば what を「吹き出しの形」にする。
上の項目以外の好み（色・デザイン）は書かない。見えない・判断できない所は推測で OK にせず LOOK にする。

台本（字幕のもと）:
{script}

予定の字幕（時刻と文字。吹き出しに出るはずのもの）:
{tel}

答えは指定の JSON だけ。captions には tel_XX.png の全部の切り出しについて、#番号（n）と、吹き出し（または字幕）に見える文字を見たままの改行で1行ずつ（lines）書く。予定の字幕に合わせて直さず、見えたとおりに写す（空なら lines は空の配列）。result は問題が1つもなければ "OK"、1つでもあれば "LOOK"。items は問題ごとに1つ：time は "0:24" のような時刻（サムネは "thumb"）、what は「空の吹き出し」「改行」「はみ出し」「UIと重なり」「誤字」「サムネ」のどれか、where は画面のどこか（例：右下の吹き出し、上のカレンダーのカード）、detail は何がどうおかしいかを日本語で短く（見えた文字をそのまま引用）。checked は見た画像の枚数。thumbnail はサムネの判定を1行（無ければ「なし」）。"""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["result", "items", "thumbnail", "checked"],
          "properties": {"result": {"type": "string", "enum": ["OK", "LOOK"]},
                         "items": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                              "required": ["time", "what", "where", "detail"],
                                                              "properties": {k: {"type": "string"} for k in ["time", "what", "where", "detail"]}}},
                         "thumbnail": {"type": "string"}, "checked": {"type": "integer"},
                         "captions": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["n", "lines"],
                                                                 "properties": {"n": {"type": "integer"}, "lines": {"type": "array", "items": {"type": "string"}}}}}}}
SCHEMA["required"].append("captions")

HEAD = set("はがをにでとものへやただゃゅょっぁぃぅぇぉャュョッァィゥェォー、。，．」』）)!！?？")  # a line must not start with these
HEAD_W = ("から", "まで", "より")
# 2026-11-18: words whose first letter is in HEAD but which may start a line (「ただし電力は」 was counted as a mistake), after 、 or a particle;
# the same lists as shorts/_template/wrap_rules.js (check_fit.js) and wrapJa() in short.html
HEAD_OK = ("ただし", "ただ", "だから", "だけど", "だが", "だって", "たとえば", "たった", "たくさん", "たぶん", "でも", "では", "ところが", "ところで",
           "とても", "とくに", "とりあえず", "もう", "もし", "もっと", "もちろん", "しかし", "しかも")
HEAD_OK_AFTER = set("、。」』）!！?？ 　はがをにでともへやよねばす")
HEAD_FREE = ("かか", "かけ", "かなり", "かつて", "かわり", "でき", "とき", "ところ")
NOPUNCT = re.compile(r"[\s、。，．,.!！?？「」『』（）()・…ー〜~]")
DIG, KATA = re.compile(r"[0-9０-９]"), re.compile(r"[\u30a1-\u30fa\u30fc]")


def head_bad(prev, line):
    """'' when `line` may start a new line after `prev` (the line above), else what is wrong."""
    if line.startswith(HEAD_FREE) or (line.startswith(HEAD_OK) and prev and prev[-1] in HEAD_OK_AFTER): return ""
    w = next((x for x in HEAD_W if line.startswith(x)), "")
    if w or line[0] in HEAD: return f"行が「{w or line[0]}」で始まる"
    a, b = (prev or " ")[-1], line[0]
    if DIG.match(a) and b not in "、。，．,!！?？ 　」』）": return "数字の途中か、数字と単位の間で改行"
    if a in "億万千百十兆" and len(prev) > 1 and DIG.match(prev[-2]) and b not in "、。，．,!！?？ 　」』）": return "数字の途中か、数字と単位の間で改行"
    if DIG.match(b) and (a in ".,，．約第" or (len(prev) > 1 and DIG.match(prev[-2]))): return "数字の途中で改行"
    if KATA.match(a) and KATA.match(b): return "カタカナ語の途中で改行"
    if re.match(r"[A-Za-z]", a) and re.match(r"[A-Za-z]", b): return "英単語の途中で改行"
    return ""


def rule_items(wd, d):
    """Checks the rules on Codex's transcription of every caption chunk, so they do not depend on Codex noticing them."""
    try: plan = {x["n"]: x for x in json.load(open(os.path.join(wd, "captions.json"), encoding="utf-8"))}
    except Exception: return []
    out = []
    for c in d.get("captions", []):
        x = plan.get(c.get("n"))
        if not x: continue
        L = [l.strip() for l in c.get("lines", []) if l.strip()]; tm = mmss(x["t"])
        if not L:
            out.append({"time": tm, "what": "空の吹き出し", "where": "吹き出し・字幕", "detail": f"文字が見えない（予定「{x['text']}」）"}); continue
        for k in range(1, len(L)):
            why = head_bad(L[k - 1], L[k])
            if why: out.append({"time": tm, "what": "改行", "where": "吹き出し・字幕", "detail": f"{why}：{' / '.join(L)}"})
        if len(L) > 1 and any(len(NOPUNCT.sub("", l)) < 3 for l in L):
            out.append({"time": tm, "what": "改行", "where": "吹き出し・字幕", "detail": f"3文字未満の行がある：{' / '.join(L)}"})
        seen, want = NOPUNCT.sub("", "".join(L)), NOPUNCT.sub("", x["text"])
        if x.get("hook") and seen and seen in want: continue   # a chunk of the giant caption of the first sentence: by design
        if x["text"] and seen != want:
            out.append({"time": tm, "what": "誤字", "where": "吹き出し・字幕", "detail": f"見えた文字「{''.join(L)}」・予定「{x['text']}」"})
    return out


def secs(s):
    m = re.match(r"\s*(\d+):(\d+(?:\.\d+)?)", str(s))
    return int(m.group(1)) * 60 + float(m.group(2)) if m else 9999


def report(wd, name, out):
    run = os.environ.get("GITHUB_RUN_ID", "local")
    head = f"# 画面の確認 {name}\n\nrun {run}・{os.environ.get('MODEL', '')}\n\n"
    try:
        d = json.load(open(os.path.join(wd, "last.json"), encoding="utf-8")); assert d["result"] in ("OK", "LOOK")
    except Exception as e:
        body = ("RESULT: FAILED\n\n" + head + f"Codex の答えが得られませんでした（{type(e).__name__}）。"
                "この動画は従来どおり、作った本人ではない Claude Sonnet のサブエージェントに1秒ごとのコマ一覧を見せて確認する"
                "（tools/auto_short.md「人の代わりの確認」2）。\n")
        open(out, "w", encoding="utf-8").write(body); print(body); return 2
    items = list(d["items"])
    for r in rule_items(wd, d):   # add the rule hits Codex did not already list (same kind within 1.5 s)
        if not any(r["what"] == x["what"] and abs(secs(r["time"]) - secs(x["time"])) <= 1.5 for x in items): items.append(r)
    items.sort(key=lambda x: secs(x["time"]))
    lines = [f"- LOOK {x['time']}｜{x['what']}｜{x['where']}｜{x['detail']}" for x in items]
    res = "LOOK" if lines else "OK"   # an item always means LOOK, whatever "result" says
    body = f"RESULT: {res}\n\n" + head + ("\n".join(lines) + "\n\n" if lines else "問題は見つかりませんでした。\n\n") + \
        f"サムネ：{d.get('thumbnail', '')}\n\n見た画像：{d.get('checked', '')}枚\n"
    open(out, "w", encoding="utf-8").write(body); print(body); return 0 if res == "OK" else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["prep"] and len(a) >= 3:
        opt = {a[i]: a[i + 1] for i in range(3, len(a) - 1, 2)}
        prep(a[1], a[2], opt.get("--script"), opt.get("--plan"), opt.get("--thumb"))
    elif a[:1] == ["report"] and len(a) == 4: sys.exit(report(a[1], a[2], a[3]))
    else: print(__doc__); sys.exit(2)
