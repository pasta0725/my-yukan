"""Official-picture choice by Codex (2026-11-14, the user's request: move work from Claude to Codex to save Claude usage).
Runs on GitHub Actions in official-images.yml (input codex_pick=yes), after tools/find_official_images.py.

  prep    <find out dir> <jobs dir>     one job folder per story: story.jpg (the candidates, bigger than on the contact sheet,
                                        numbered like candidates.json) and info.md (the article and each candidate's page/size)
  collect <find out dir> <jobs dir> <out dir>
                                        checks every <job>/pick.json and writes <out>/picks_codex.json (the format
                                        tools/pick_official_images.py takes) and <out>/report.md (picked / skipped and why)
"""
import io, json, os, re, sys

REFERER = "https://rina-tech-news.pages.dev/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def article(date, sid):
    try:
        for a in json.load(open(f"data/{date}.json", encoding="utf-8"))["articles"]:
            if a["id"] == sid: return a
    except Exception:
        pass
    return {}


def story_info(c, a):
    sources = [a.get("source_url")]
    sources.extend(r.get("url") if isinstance(r, dict) else r for r in a.get("refs") or [])
    sources = list(dict.fromkeys(url for url in sources if isinstance(url, str) and url))
    txt = [b.get("text", "") for b in a.get("body", []) if b.get("type") in ("h", "p")]
    pictures = [a.get("image") or {}]
    for b in a.get("body", []):
        if b.get("type") == "img":
            pictures.append(b)
        elif b.get("type") == "gallery":
            pictures.extend(b.get("items", []))
    pictures = [p for p in pictures if p.get("src")]
    press = sum(1 for p in pictures if p.get("kind") == "press")
    info = [f"# {c['title']}", "", f"summary: {c.get('summary', '')}", "", "## article text", *txt, "",
            "## article source URLs", *(sources or ["(none)"]), "",
            f"## official pictures already in the article: {press}",
            "", "## pictures already in the article (caption | image URL)",
            "([ニュースサイトの画像] = a news site's picture, not an official one)",
            *([f"{'' if p.get('kind') == 'press' else '[ニュースサイトの画像] '}{p.get('caption', '')} | {p['src']}" for p in pictures] or ["(none)"]),
            "", "## candidates (n | size | page it was found on | credit | alt text | image URL)",
             "([公式ページ] before the page = the research step found it as this story's official page)"]
    info += [f"{im['n']} | {im.get('w')}x{im.get('h')} | {'[公式ページ] ' if im.get('official') else ''}{im['page']} | {im.get('credit', '')} | {im.get('alt', '')} | {im.get('src', '')}" for im in c["imgs"]]
    return "\n".join(info) + "\n"


def prep(src, jobs):
    cand = json.load(open(os.path.join(src, "candidates.json"), encoding="utf-8"))
    os.makedirs(jobs, exist_ok=True)
    if not cand:
        print("pick jobs: 0")
        return

    import requests
    from PIL import Image, ImageDraw, ImageFont
    try: f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    except Exception: f1 = ImageFont.load_default()
    CW, CH, COLS = 480, 330, 4
    for sid, c in cand.items():
        d = os.path.join(jobs, sid); os.makedirs(d, exist_ok=True)
        imgs = c["imgs"]
        rows = (len(imgs) + COLS - 1) // COLS
        sheet = Image.new("RGB", (CW * COLS, (CH + 50) * rows), "white")
        dr = ImageDraw.Draw(sheet)
        for i, im in enumerate(imgs):
            x, y = (i % COLS) * CW, (i // COLS) * (CH + 50)
            try:
                r = requests.get(im["src"], headers={"User-Agent": UA, "Referer": REFERER}, timeout=30)
                pic = Image.open(io.BytesIO(r.content)).convert("RGB"); pic.thumbnail((CW - 10, CH - 10))
                sheet.paste(pic, (x + (CW - pic.width) // 2, y + (CH - pic.height) // 2))
            except Exception:
                dr.text((x + 20, y + 140), "(could not load)", fill="red", font=f1)
            dr.rectangle([x, y + CH, x + 70, y + CH + 48], fill=(255, 138, 0))
            dr.text((x + 12, y + CH), str(im["n"]), fill="black", font=f1)
            dr.rectangle([x, y, x + CW - 1, y + CH + 49], outline=(190, 190, 190))
        sheet.save(os.path.join(d, "story.jpg"), quality=88)
        a = article(c["date"], sid)
        with open(os.path.join(d, "info.md"), "w", encoding="utf-8") as f:
            f.write(story_info(c, a))
    print("pick jobs:", len(cand))


def missing_pick_reason(job):
    try:
        with open(os.path.join(job, "codex.log"), encoding="utf-8", errors="replace") as f:
            attempts = re.split(r"(?m)^--- attempt \d+ model=\S+ rc=(-?\d+|timeout)[ \t]*$", f.read())
    except FileNotFoundError:
        return "実行記録がありません"
    if len(attempts) > 1:
        status, log = attempts[-2:]
        if status == "timeout":
            return "時間切れ"
        if status != "0":
            if re.search(r"you['’]ve hit your usage limit", log, re.I):
                return "Codex の利用上限"
            return f"Codex の実行に失敗（終了番号 {status}）"
    return "選んだ結果のファイルがありません"


def all_failed(rows):
    """Issues #77/#109: when every story failed the run still ends as a success, so the first line of report.md must say it."""
    if not rows or any(result != "未処理" for _, result, _ in rows): return []
    return [f"全件失敗（{'、'.join(sorted({w for *_, w in rows}))}）。一覧画像を見て自分で選ぶ", ""]


def selftest():
    lost = ("a", "未処理", "Codex の実行に失敗（終了番号 1）")
    assert all_failed([lost, ("b", *lost[1:])]) == ["全件失敗（Codex の実行に失敗（終了番号 1））。一覧画像を見て自分で選ぶ", ""]
    assert all_failed([lost, ("b", "2枚", "")]) == all_failed([lost, ("b", "選ばず", "")]) == all_failed([]) == []
    im = {"n": 1, "page": "https://example.com/p", "alt": "HD 25", "src": "https://example.com/2026/05/hd-490-pro.jpg"}
    assert "| HD 25 | https://example.com/2026/05/hd-490-pro.jpg\n" in story_info({"title": "t", "imgs": [im]}, {})   # Issue #139
    assert "[公式ページ] https" not in story_info({"title": "t", "imgs": [im]}, {})
    assert "| [公式ページ] https://example.com/p |" in story_info({"title": "t", "imgs": [dict(im, official=True)]}, {})
    have = {"image": {"src": "https://example.com/small.jpg", "kind": "press", "caption": "ドローンの想像図"}, "body": [{"type": "img", "src": ""}, {"type": "img", "src": "https://example.com/news.jpg", "kind": "ogp", "caption": "グラフ"}]}
    info = story_info({"title": "t", "imgs": [im]}, have)
    assert "in the article: 1\n" in info and "\nドローンの想像図 | https://example.com/small.jpg\n" in info
    assert "\n[ニュースサイトの画像] グラフ | https://example.com/news.jpg\n\n## candidates" in info
    print("selftest ok")


def collect(src, jobs, out):
    cand = json.load(open(os.path.join(src, "candidates.json"), encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    picks, rows = {}, []
    for sid, c in cand.items():
        job = os.path.join(jobs, sid)
        f = os.path.join(job, "pick.json")
        if not os.path.exists(f):
            rows.append((sid, "未処理", missing_pick_reason(job)))
            continue
        try:
            p = json.load(open(f, encoding="utf-8"))
            items = p.get(sid, p.get("picks", [])) if isinstance(p, dict) else p
            assert isinstance(items, list)
        except Exception as e:
            rows.append((sid, "却下", f"invalid: {e}")); continue
        ns = {im["n"] for im in c["imgs"]}
        ok, bad = [], []
        for it in items:
            n, cap = (it.get("n"), str(it.get("caption", "")).strip()) if isinstance(it, dict) else (None, "")
            if n not in ns: bad.append(f"unknown n {n}"); continue
            if any(o["n"] == n for o in ok): continue
            if not cap or len(cap) > 60 or not re.search(r"[぀-ヿ一-鿿]", cap) or re.search(r"https?://", cap):
                bad.append(f"bad caption for {n}"); continue
            ok.append({"n": n, "caption": cap})
        if bad: rows.append((sid, "却下", "; ".join(bad))); continue
        why = ""
        if os.path.exists(os.path.join(jobs, sid, "why.txt")): why = open(os.path.join(jobs, sid, "why.txt"), encoding="utf-8").read().strip().replace("\n", " ")[:200]
        if ok: picks[sid] = ok
        rows.append((sid, f"{len(ok)}枚" if ok else "選ばず", why))
    json.dump(picks, open(os.path.join(out, "picks_codex.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rep = all_failed(rows) + [f"# Codexの公式画像選び：{len(picks)}本に{sum(len(v) for v in picks.values())}枚（候補のある{len(cand)}本中）", "",
           "| 記事id | 結果 | 理由 |", "|---|---|---|"] + [f"| {s} | {r} | {w.replace('|', '/')} |" for s, r, w in rows]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    if sys.argv[1] == "prep": prep(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "collect": collect(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "--selftest": selftest()
    else: sys.exit(__doc__)
