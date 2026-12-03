"""Codex research helper (2026-11-10, user: let ChatGPT/Codex share the searching so Claude's 200-search limit is not hit).
Runs on GitHub Actions (.github/workflows/codex-research.yml).

  split:  python3 tools/research_pages.py split <stories.json> <n> <out_dir> [max_refs]
          stories.json = [{"id","title","summary","source_url"}...] or an edition file data/<ED>.json -> <out_dir>/shard_<k>.json
  fetch:  python3 tools/research_pages.py fetch <found.json> <out_dir>
          found.json = {"<id>": {"refs":[{"url","site","title"}], "official":{"url","images":[...]}}} (what Codex wrote)
          -> <out_dir>/<id>.txt  (each page: '===== url' line then its text) and <out_dir>/<id>.json (the found list, checked)
  export: python3 tools/research_pages.py export data/<ED>.json <dir>      one file <dir>/<id>.json per article (for the rewrite workers)
  import: python3 tools/research_pages.py import data/<ED>.json <dir>      put rewritten <dir>/<id>.json back (same id; id/category/image kept),
          and copy title/summary into data/x-todo.json
  imgjobs: python3 tools/research_pages.py imgjobs <research/ED dir> imgjobs/<ED>.json
          official pages Codex found -> {"<id>": [url]} for official-images.yml's "extra" input
"""
import json, os, re, sys, concurrent.futures as cf
from urllib.parse import urlparse

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"}

# Codex sometimes labels a news site or a social post as an official page.
NOT_OFFICIAL = {"seroundtable.com", "cbsnews.com", "kabutan.jp", "smartscope.blog", "newsweekjapan.jp", "muse.ai", "itmedia.co.jp",
                "impress.co.jp", "gizmodo.jp", "gizmodo.com", "techcrunch.com", "theverge.com", "engadget.com", "cnet.com", "zdnet.com",
                "mynavi.jp", "nikkei.com", "reuters.com", "bloomberg.com", "bloomberg.co.jp", "news.yahoo.co.jp", "finance.yahoo.co.jp",
                "livedoor.com", "4gamer.net", "famitsu.com", "dengekionline.com", "gamespark.jp", "gigazine.net", "gori.me", "sorae.info",
                "minkabu.jp", "kabuyoho.jp", "traders.co.jp", "note.com", "hatenablog.com", "hatenablog.jp", "medium.com", "wikipedia.org",
                "reddit.com", "9to5mac.com", "9to5google.com", "macrumors.com", "androidauthority.com", "wccftech.com", "tomshardware.com",
                "phileweb.com", "ascii.jp", "businessinsider.com", "businessinsider.jp", "forbes.com", "forbesjapan.com", "cnbc.com", "bbc.com",
                "nhk.or.jp", "asahi.com", "yomiuri.co.jp", "mainichi.jp", "sankei.com", "jiji.com", "kyodo.co.jp",
                "saitama-np.co.jp", "roadandtrack.com", "fox2detroit.com", "xenospectrum.com", "tweaktown.com",
                "digitaltoday.co.kr", "tv-asahi.co.jp"}


def page_host(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme in ("http", "https"):
            return (parsed.hostname or "").rstrip(".")
    except ValueError:
        pass
    return ""


def not_official(host):
    if host in {"x.com", "www.x.com", "twitter.com", "www.twitter.com", "mobile.twitter.com"}:
        return True
    return any(host == domain or host.endswith("." + domain) for domain in NOT_OFFICIAL)


def text_of(u):
    import requests
    from bs4 import BeautifulSoup
    try:
        r = requests.get(u, headers=UA, timeout=30)
        r.encoding = r.apparent_encoding if r.encoding in (None, "ISO-8859-1") else r.encoding
        if "pdf" in r.headers.get("content-type", ""): return r.status_code, "(PDF: not extracted)"
        s = BeautifulSoup(r.text, "html.parser")
        for t in s(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]): t.decompose()
        body = s.find("article") or s.find("main") or s.body or s
        return r.status_code, re.sub(r"\n\s*\n+", "\n", body.get_text("\n")).strip()[:20000]
    except Exception as e:
        return 0, f"(failed: {e})"


if sys.argv[1] == "split":
    src, n, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
    d = json.load(open(src))
    arts = d["articles"] if isinstance(d, dict) else d
    rows = [{"id": a["id"], "title": a["title"], "summary": a.get("summary", ""), "source_url": a.get("source_url", ""),
             "have": [r.get("url") for r in a.get("refs", []) if isinstance(r, dict)]} for a in arts]
    if len(sys.argv) > 5: rows = [r for r in rows if len(r["have"]) <= int(sys.argv[5])]   # only stories with few refs
    os.makedirs(out, exist_ok=True)
    for k in range(n):
        json.dump(rows[k::n], open(f"{out}/shard_{k}.json", "w"), ensure_ascii=False, indent=1)
    print(len(rows), "stories in", n, "shards")

elif sys.argv[1] == "fetch":
    found, out = json.load(open(sys.argv[2])), sys.argv[3]
    if not isinstance(found, dict) or not found:
        sys.exit("調査結果がありません。検索の記録を確認してください。")
    os.makedirs(out, exist_ok=True)

    def job(item):
        sid, f = item
        refs = [r for r in f.get("refs", []) if isinstance(r, dict) and str(r.get("url", "")).startswith("http")][:5]
        off = f.get("official")
        host = page_host(str(off.get("url", ""))) if isinstance(off, dict) else ""
        if not host or not_official(host):
            off = {}
        urls = [r["url"] for r in refs] + ([off["url"]] if off else [])
        parts, ok = [], 0
        for u in dict.fromkeys(urls):
            st, t = text_of(u)
            ok += 200 <= st < 300 and len(t) > 500
            parts.append(f"===== {u}\n(status {st})\n{t}")
        open(f"{out}/{sid}.txt", "w").write("\n\n".join(parts))
        json.dump({"refs": refs, "official": off}, open(f"{out}/{sid}.json", "w"), ensure_ascii=False, indent=1)
        return sid, len(refs), ok

    with cf.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(job, found.items()))
    for sid, n, ok in res: print(sid, "refs", n, "pages ok", ok)
    print("stories", len(res), "avg refs", round(sum(r[1] for r in res) / max(1, len(res)), 2))

elif sys.argv[1] == "export":
    ed, out = sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    for a in json.load(open(ed))["articles"]:
        json.dump(a, open(f"{out}/{a['id']}.json", "w"), ensure_ascii=False, indent=1)
    print("exported", len(os.listdir(out)))

elif sys.argv[1] == "import":
    ed, src = sys.argv[2], sys.argv[3]
    d = json.load(open(ed)); n = 0; bad = []
    for i, a in enumerate(d["articles"]):
        f = f"{src}/{a['id']}.json"
        if not os.path.exists(f): continue
        try:
            b = json.load(open(f))
            assert isinstance(b.get("body"), list) and b.get("title") and any(x.get("type") == "rina" for x in b["body"])
        except Exception as e:
            bad.append(f"{a['id']}: {e}"); continue
        for k in ("id", "category", "image"):
            if k in a: b[k] = a[k]
        refs = [r for r in b.get("refs", []) if isinstance(r, dict) and str(r.get("url", "")).startswith("http")]
        b["refs"] = list({r["url"]: r for r in refs}.values())[:6]
        if b != a: d["articles"][i] = b; n += 1
    json.dump(d, open(ed, "w"), ensure_ascii=False, indent=1)
    xt = os.path.join(os.path.dirname(ed), "x-todo.json")
    if os.path.exists(xt):
        x = json.load(open(xt)); by = {a["id"]: a for a in d["articles"]}
        for r in x.get("articles", []):
            if r["id"] in by: r["title"], r["summary"] = by[r["id"]]["title"], by[r["id"]]["summary"]
        json.dump(x, open(xt, "w"), ensure_ascii=False, indent=1)
    print("updated", n, "articles; skipped (broken):", bad)
    print("avg refs", round(sum(len(a.get("refs", [])) for a in d["articles"]) / max(1, len(d["articles"])), 2))

elif sys.argv[1] == "imgjobs":
    src, out = sys.argv[2], sys.argv[3]
    jobs, dropped = {}, []
    for f in sorted(os.listdir(src)):
        if not f.endswith(".json"): continue
        u = str((json.load(open(f"{src}/{f}")).get("official") or {}).get("url", ""))
        host = page_host(u)
        if not host: continue
        if not_official(host): dropped.append(f"{f[:-5]} {host}"); continue
        jobs[f[:-5]] = [u]
    if dropped: print("not official (dropped):", *dropped, sep="\n  ")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    json.dump(jobs, open(out, "w"), ensure_ascii=False, indent=1)
    print("official pages:", len(jobs))
