"""Fetch every worker's news listings AND the article pages on GitHub, before the edition workers start (2026-11-12, Issue #7).
The workers then read local files only: a worker that opens a page it did not get from its own WebSearch makes the
session ask the user for permission, which the user does not want.
usage: python3 tools/fetch_news.py <edition id> <out dir> [per_site]
in:  tools/news_sites.json  {worker: {"period_h": 72, "sites": [{"name", "urls": [feed or page, fallbacks...]}]}}
out: <out>/<worker>/index.md   one line per story: id | published | site | title | url (no publish date = at the end;
                               （再掲か：…） = the page text says it is an older story published again)
     <out>/<worker>/<id>.txt   URL, TITLE, PUBLISHED, OG_IMAGE, IMAGES (URL | 画像の説明), then the page text (up to 15000 chars)
     <out>/report.md           which site gave how many stories, and the failures (wrong feed url, refused page)"""
import concurrent.futures as cf, datetime as dt, json, os, re, sys, time
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin, urlparse
import feedparser, requests
from bs4 import BeautifulSoup

ED, OUT = sys.argv[1], sys.argv[2]
PER_SITE = int(sys.argv[3]) if len(sys.argv) > 3 else 12
CFG = {k: v for k, v in json.load(open("tools/news_sites.json", encoding="utf-8")).items() if not k.startswith("_")}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
      "Accept-Language": "ja,en;q=0.8"}
NOW = dt.datetime.now(dt.timezone.utc)
JST = dt.timezone(dt.timedelta(hours=9))
os.makedirs(OUT, exist_ok=True)


def published_urls():
    try:
        with open("data/index.json", encoding="utf-8") as f:
            editions = json.load(f).get("editions", [])
    except (OSError, ValueError):
        return set()
    used = set()
    for edition in editions:
        if edition == ED:
            continue
        try:
            with open(f"data/{edition}.json", encoding="utf-8") as f:
                used.update(a["source_url"] for a in json.load(f)["articles"])
        except (OSError, ValueError, KeyError):
            continue
    return used


USED = published_urls()


def get(u, timeout=25):
    r = requests.get(u, headers=UA, timeout=timeout)
    r.raise_for_status()
    if r.encoding in (None, "ISO-8859-1"): r.encoding = r.apparent_encoding
    return r


def when(s):
    """公開日時と、時刻まで分かったかを返す。"""
    if not s:
        return None, False
    s = s.strip().replace("Z", "+00:00")
    try:
        day = dt.date.fromisoformat(s)
        return dt.datetime.combine(day, dt.time(), JST), False
    except ValueError:
        pass
    for f in (parsedate_to_datetime, dt.datetime.fromisoformat):
        try:
            d = f(s)
            return (d if d.tzinfo else d.replace(tzinfo=JST)), True
        except Exception: pass
    m = re.search(r"(20\d\d)[-/.年](\d{1,2})[-/.月](\d{1,2})", s)
    if m:
        try: return dt.datetime(int(m[1]), int(m[2]), int(m[3]), 12, tzinfo=JST), False
        except ValueError: pass
    return None, False


# 「初出：2026年11月16日」「2026年4月の記事を編集して再掲載しています」など、日付のある断り書き（Issue #141）。
# 「9月29日初出」「2026年9月29日に公開した記事を再構成」のような書き方も拾う。「初出勤」「無断転載」は別の意味なので拾わない。
REPRINT = re.compile(r"初出(?![場演展荷勤社])[^。]{0,30}?(?:\d{4}-\d{1,2}-\d{1,2}|\d{1,4}[年月/.]\s*\d{1,2}(?:[月/.]\s*\d{1,2}日?)?)"
                     r"|\d{1,4}[年月/][^。]{0,40}?(?:再掲|再編集|再公開|再配信)"
                     r"|(?:\d{4}[年/.-]\s*\d{1,2}[月/.-]|\d{1,2}月)\s*\d{1,2}日?[^。\d]{0,6}?初出(?![場演展荷勤社])"
                     r"|\d{1,4}[年月/][^。]{0,40}?記事(?:を|から)[^。]{0,12}?(?:再構成|再録|(?<!無断)転載)")


def reprint_note(text):
    m = REPRINT.search(text)
    return re.sub(r"[\s|]+", " ", m[0]) if m else ""


def from_feed(text):
    f = feedparser.parse(text)
    out = []
    for e in f.entries:
        d = None
        for k in ("published_parsed", "updated_parsed", "created_parsed"):
            if e.get(k): d = dt.datetime(*e[k][:6], tzinfo=dt.timezone.utc); break
        if e.get("link") and e.get("title"): out.append({"title": re.sub(r"\s+", " ", e.title).strip(), "url": e.link, "date": d})
    return out


def eligible(items, cut):
    fresh = []
    for item in items:
        url = item["url"]
        if url.startswith("http://"):
            url = "https://" + url[7:]
        if url not in USED and (not item["date"] or item["date"] >= cut):
            fresh.append(item)
    return fresh


def apply_known_dates(items, dates):
    for item in items:
        if item["date"]:
            dates[item["url"]] = item["date"]
        else:
            item["date"] = dates.get(item["url"])


def from_page(u, html, cut, dates):
    """ページの配信一覧を試し、候補が少なければページ内のリンクも見る。"""
    s = BeautifulSoup(html, "html.parser")
    best_feed, best_source, best_count = [], "", 0
    for l in s.find_all("link", rel="alternate"):
        if "rss" in (l.get("type") or "") or "atom" in (l.get("type") or ""):
            try:
                feed_url = urljoin(u, l["href"])
                # 日本語（/ja/）のページに書かれた、ほかの言語の配信は使わない（Netflixの /fr/ や /es_es/ のRSS、Issue #141）。
                if urlparse(u).path.startswith("/ja/") and re.match(r"/(?!ja[-_/])[a-z]{2}(?:[-_][A-Za-z0-9]{2,4})?/", urlparse(feed_url).path): continue
                items = from_feed(get(feed_url).text)
                apply_known_dates(items, dates)
                count = len(eligible(items, cut))
                if count >= 3: return items, "feed:" + feed_url
                if count > best_count:
                    best_feed, best_source, best_count = items, "feed:" + feed_url, count
            except Exception: pass
    source = urlparse(u)
    netflix_japan = source.hostname == "about.netflix.com" and source.path.rstrip("/") == "/ja/newsroom"
    host, seen, out = source.netloc, set(), []
    for a in s.find_all("a", href=True):
        h = urljoin(u, a["href"]).split("#")[0]
        t = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        p = urlparse(h)
        if p.netloc != host or h in seen or len(t) < 12 or len(p.path) < 8 or h.rstrip("/") == u.rstrip("/"): continue
        # Netflixの日本向け一覧からは、日本語と英語の公式記事へのリンクを拾う。
        if netflix_japan and not re.fullmatch(r"/(?:ja|en)/news/[^/]+/?", p.path):
            continue
        # Google Japan Blog の製品記事には、URL に年や /news/ がないものもある。
        google_article = p.hostname == "blog.google" and re.fullmatch(r"/intl/ja-jp/products/[^/]+/[^/]+/?", p.path)
        if not google_article and not re.search(r"\d{4,}|/20\d\d|/news/|/article|/press|/blog/|/topics/", p.path): continue
        seen.add(h); out.append({"title": t[:120], "url": h, "date": dates.get(h)})
    out = out[:40]
    if best_count > len(eligible(out, cut)):
        return best_feed, best_source
    return out, "page"


def listing(site, cut):
    errs = []
    dates = {}
    best_items, best_source, best_count = [], "", 0
    for u in site["urls"]:
        try:
            r = get(u)
            body = r.text
            ct = r.headers.get("content-type", "")
            if "xml" in ct or "rss" in ct or body.lstrip()[:200].lstrip("﻿").startswith("<?xml") or "<rss" in body[:500] or "<feed" in body[:500]:
                items, how = from_feed(body), "feed"
            elif "json" in ct:
                j = r.json(); j = j if isinstance(j, list) else next((v for v in j.values() if isinstance(v, list)), [])
                items = [{"title": x.get("title", ""), "url": urljoin(u, x.get("url") or x.get("link") or ""), "date": when(x.get("date") or x.get("published") or "")[0]} for x in j if isinstance(x, dict)]
                how = "json"
            else:
                items, how = from_page(u, body, cut, dates)
            apply_known_dates(items, dates)
            source = f"{how} {u}"
            count = len(eligible(items, cut))
            if count >= 3:
                return items, source, errs
            if count > best_count or (count == best_count == 0 and len(items) > len(best_items)):
                best_items, best_source, best_count = items, source, count
            if not items:
                errs.append(f"{u}: no items")
        except Exception as e:
            errs.append(f"{u}: {type(e).__name__} {str(e)[:80]}")
    return best_items, best_source, errs


def page(u):
    try:
        r = get(u, 30)
        if "pdf" in r.headers.get("content-type", ""): return {"ok": False, "text": "(PDF)"}
        s = BeautifulSoup(r.text, "html.parser")
        meta = lambda *ks: next((m.get("content") for k in ks for m in s.find_all("meta", attrs={"property": k}) + s.find_all("meta", attrs={"name": k}) if m.get("content")), "")
        explicit_pub = meta("article:published_time", "og:published_time", "pubdate", "DC.date.issued")
        pub = explicit_pub or meta("date", "dc.date")
        if not pub:
            t = s.find("time"); pub = (t.get("datetime") or t.get_text(strip=True)) if t else ""
        og = meta("og:image", "twitter:image")
        for t in s(["script", "style", "nav", "header", "footer", "aside", "form", "noscript", "iframe"]): t.decompose()
        body = s.find("article") or s.find("main") or s.body or s
        imgs, seen = [], set()
        for im in body.find_all("img"):
            src = im.get("data-src") or im.get("data-original") or im.get("src") or ""
            if not src or src.startswith("data:"): continue
            src = urljoin(u, src)
            if src in seen or re.search(r"logo|icon|avatar|banner|sprite|blank|pixel|ads?[/_.]|media-amazon|_SL\d+_", src, re.I): continue
            description = (im.get("alt") or "").strip()
            if not description:
                figure = im.find_parent("figure")
                if figure is not None and len(figure.find_all("img", limit=2)) == 1:
                    caption = figure.find("figcaption", recursive=False)
                    if caption is not None:
                        description = caption.get_text(" ", strip=True)
            description = re.sub(r"\s+", " ", description).strip()[:80]
            seen.add(src); imgs.append(f"{src} | {description}")
        text = re.sub(r"\n{3,}", "\n\n", body.get_text("\n", strip=True))
        return {"ok": bool(text), "pub": pub, "has_explicit_pub": bool(explicit_pub),
                "og": og, "imgs": imgs[:15], "text": text[:15000]}
    except Exception as e:
        return {"ok": False, "text": f"(could not open: {type(e).__name__} {str(e)[:80]})"}


t0 = time.time()
cuts = {w: NOW - dt.timedelta(hours=c["period_h"]) for w, c in CFG.items()}
jobs = {(w, i): s for w, c in CFG.items() for i, s in enumerate(c["sites"])}
with cf.ThreadPoolExecutor(12) as ex:
    lists = dict(zip(jobs, ex.map(lambda j: listing(jobs[j], cuts[j[0]]), jobs)))

report, picked = [f"# ニュース一覧の取得 {ED}（{dt.datetime.now(JST):%m-%d %H:%M}）", ""], {}
for w, c in CFG.items():
    rows = []
    for i, s in enumerate(c["sites"]):
        items, how, errs = lists[(w, i)]
        fresh = eligible(items, cuts[w])
        fresh.sort(key=lambda x: x["date"] or NOW, reverse=True)
        fresh = fresh[:PER_SITE]
        rows += [dict(x, site=s["name"]) for x in fresh]
        report.append(f"- {w} {s['name']}: {len(fresh)}本（全{len(items)}） {how}" + ("".join(f"\n  - 失敗 {e}" for e in errs) if errs else ""))
    seen = set(); picked[w] = [r for r in rows if not (r["url"] in seen or seen.add(r["url"]))]

urls = sorted({r["url"] for rs in picked.values() for r in rs})
with cf.ThreadPoolExecutor(16) as ex: pages = dict(zip(urls, ex.map(page, urls)))

for w, rows in picked.items():
    d = os.path.join(OUT, w); os.makedirs(d, exist_ok=True)
    idx = [f"# {w} の候補（{ED}、GitHub で取得済み。ページを開かずにこのフォルダのファイルを読む）", "id | 公開 | サイト | 見出し | URL"]
    cut_day = cuts[w].astimezone(JST).date()
    kept, expired = [], 0
    for r in rows:
        p = pages[r["url"]]
        page_pub = p.get("pub", "")
        pub = r["date"].astimezone(JST).strftime("%Y-%m-%d %H:%M") if r["date"] else (page_pub or "?")
        # 配信一覧の日付は更新日の場合がある。記事ページに明記された公開日を優先する。
        if p.get("has_explicit_pub") or not r["date"]:
            # 時刻がない公開日もあるので、境目の日は候補に残す。
            published, has_time = when(page_pub)
            if published:
                local_pub = published.astimezone(JST)
                too_old = published < cuts[w] if has_time else local_pub.date() < cut_day
                if too_old:
                    expired += 1
                    continue
                pub = local_pub.strftime("%Y-%m-%d %H:%M") if has_time else local_pub.date().isoformat()
        kept.append((r, p, pub))
    kept.sort(key=lambda x: x[2] == "?")   # 公開日が分からない候補は最後にまとめる
    for n, (r, p, pub) in enumerate(kept, 1):
        note = reprint_note(p["text"]) if p["ok"] else ""
        sid = f"{w}-{n:02d}"
        idx.append(f"{sid} | {pub} | {r['site']} | {r['title']} | {r['url']}" + ("" if p["ok"] else " | （本文なし）") + (f" | （再掲か：{note}）" if note else ""))
        with open(os.path.join(d, sid + ".txt"), "w", encoding="utf-8") as f:
            f.write(f"URL: {r['url']}\nTITLE: {r['title']}\nSITE: {r['site']}\nPUBLISHED: {pub} (page: {p.get('pub', '')})\nOG_IMAGE: {p.get('og', '')}\nIMAGES:\n"
                    + "".join(f"- {x}\n" for x in p.get("imgs", [])) + "\nTEXT:\n" + p["text"] + "\n")
    open(os.path.join(d, "index.md"), "w", encoding="utf-8").write("\n".join(idx) + "\n")
    if expired:
        report.append(f"- {w}: 記事ページで公開日が期間外と分かった候補を{expired}本除外")

ok = sum(1 for p in pages.values() if p["ok"])
report += ["", f"記事ページ {ok}/{len(urls)} 本の本文を取得。{time.time() - t0:.0f}秒"]
open(os.path.join(OUT, "report.md"), "w", encoding="utf-8").write("\n".join(report) + "\n")
print("\n".join(report))
