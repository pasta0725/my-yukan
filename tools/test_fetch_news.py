"""少ない候補、空の本文、期間外と掲載済みの記事を、実際の号を使って通信なしで確かめる。"""
import contextlib
import datetime as dt
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch


class FetchNewsTests(unittest.TestCase):
    def test_candidate_selection_and_article_text(self):
        script = Path(__file__).with_name("fetch_news.py").resolve()
        edition = "2026-11-26-am"
        data = script.parent.parent / "data"
        previous_edition = "2026-11-25-pm"
        previous_data = (data / (previous_edition + ".json")).read_text(encoding="utf-8")
        previous = json.loads(previous_data)["articles"][:2]
        current_data = (data / (edition + ".json")).read_text(encoding="utf-8")
        articles = json.loads(current_data)["articles"][:6]
        entries = [{"title": a["title"], "url": a["source_url"]} for a in articles]
        site = "https://example.invalid/"
        old_home = "https://www.publickey1.jp/"
        google_home = "https://blog.google/intl/ja-jp/"
        google_edition = json.loads((data / "2026-11-10-pm.json").read_text(encoding="utf-8"))
        google_article = next(a for a in google_edition["articles"] if a["id"] == "service-google-ai-mode-restaurant")
        google_url = next(ref["url"] for ref in google_article["refs"] if ref["url"].startswith(google_home))
        google_entry = {"title": google_article["title"], "url": google_url}
        netflix_home = "https://about.netflix.com/ja/newsroom"
        netflix_edition = json.loads((data / "2026-12-08-pm.json").read_text(encoding="utf-8"))
        netflix_articles = {a["id"]: a for a in netflix_edition["articles"]}
        netflix_jp = netflix_articles["service-netflix-kanazawa-contract"]
        netflix_en = netflix_articles["service-culinary-class-wars-s3"]
        netflix_entries = [
            {"title": netflix_jp["title"], "url": next(r["url"] for r in netflix_jp["refs"] if "/ja/news/" in r["url"])},
            {"title": netflix_en["title"], "url": netflix_en["source_url"]},
        ]
        lists = {site + str(n): entries[:n] for n in (1, 2, 3)}
        lists[site + "old"] = [dict(entry, date="2000-01-01") for entry in entries[:3]]
        lists[site + "recent"] = [entries[1]]
        lists[site + "mostly-old"] = [entries[3], *lists[site + "old"]]
        lists[site + "newer"] = entries[3:]
        lists[site + "old-link"] = lists[site + "old"][:1]
        lists[site + "published"] = [
            {"title": a["title"], "url": a["source_url"].replace("https://", "http://", 1)}
            for a in previous
        ] + [entries[1]]
        sources = json.loads((script.parent / "news_sites.json").read_text(encoding="utf-8"))["future_A"]
        future_examples = {
            "日経クロステック": ("2026-12-05-pm", "ai-physical-ai-kanade"),
            "TechCrunch（交通）": ("2026-12-04-am", "future-tesla-cybercab-service-centers"),
            "TechCrunch（宇宙）": ("2026-12-02-pm", "future-spacex-nvidia-kyber"),
        }
        future_sites = {s["name"]: s for s in sources["sites"] if s["name"] in future_examples}
        self.assertEqual(future_sites.keys(), future_examples.keys())
        future_entries = []
        future_feeds = {url: [] for s in future_sites.values() for url in s["urls"]}
        article_text = {a["source_url"]: a["summary"] for a in articles[1:]}
        for name, source in future_sites.items():
            day, sid = future_examples[name]
            stories = json.loads((data / f"{day}.json").read_text(encoding="utf-8"))["articles"]
            story = next(a for a in stories if a["id"] == sid)
            url = story["source_url"]
            entry = {"title": story["title"], "url": url}
            future_entries.append(entry)
            future_feeds[source["urls"][0]] = [dict(
                entry, link=url, published_parsed=dt.date.fromisoformat(story["published"]).timetuple(),
            )]
            article_text[url] = story["summary"]
        article_text[articles[0]["source_url"]] = ""
        article_text[google_entry["url"]] = google_article["summary"]
        article_text.update({entry["url"]: article["summary"]
                             for entry, article in zip(netflix_entries, (netflix_jp, netflix_en))})
        pictured = articles[2]
        picture = next(b for b in pictured["body"] if b["type"] == "img" and b.get("page") == pictured["source_url"])
        image = Mock(get={"src": picture["src"], "alt": ""}.get)
        caption = Mock(get_text=Mock(return_value=picture["caption"]))
        image.find_parent.return_value = Mock(find_all=Mock(return_value=[image]), find=Mock(return_value=caption))
        dated_articles = json.loads((data / "2026-12-05-pm.json").read_text(encoding="utf-8"))["articles"][:3]
        dated_entries = [{"title": a["title"], "url": a["source_url"]} for a in dated_articles]
        # 一覧には新しい日付があっても、記事ページが示す公開日時で判断する。
        lists[site + "dated-pages"] = [
            dict(dated_entries[0], date="2026-12-08T14:00:00+09:00"),
            dict(dated_entries[1], date="2026-12-08T14:00:00+09:00"),
            dated_entries[2],
        ]
        article_text.update({a["source_url"]: a["summary"] for a in dated_articles})
        page_dates = {a["summary"]: stamp for a, stamp in zip(dated_articles, (
            "2026-12-05T13:59:00+09:00", "2026-12-05T05:00:00Z", "2026-12-05",
        ))}

        class FixedDateTime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 12, 8, 5, tzinfo=dt.timezone.utc).astimezone(tz)

        feed_paths = ("old-feed", "short-feed")
        feeds = {
            "old-feed": [dict(entry, link=entry["url"], published_parsed=(2000, 1, 1, 0, 0, 0))
                         for entry in entries[:2]] + [dict(entries[2], link=entries[2]["url"])],
            "short-feed": [dict(entry, link=entry["url"]) for entry in entries[2:4]],
        }

        # Netflixの日本語ページに書かれた、ほかの言語の配信は使わない（Issue #141）。
        foreign_feeds = [f"https://about.netflix.com/{lang}/feed.xml" for lang in ("fr", "es_es", "pt-BR", "zh_hant")]
        for feed in foreign_feeds:
            future_feeds[feed] = [{"title": f"News {n}", "link": feed.replace("feed.xml", f"news/{n}")} for n in range(3)]

        def respond(url, **kwargs):
            if url in future_feeds:
                return Mock(text=url, headers={"content-type": "application/rss+xml"}, encoding="utf-8")
            if url in lists:
                return Mock(text="", headers={"content-type": "application/json"},
                            encoding="utf-8", **{"json.return_value": lists[url]})
            if url == site + "missing":
                return Mock(**{"raise_for_status.side_effect": OSError("404")})
            if url == old_home:
                return Mock(text="old-home", headers={"content-type": "text/html"}, encoding="utf-8")
            if url == google_home:
                return Mock(text="google-home", headers={"content-type": "text/html"}, encoding="utf-8")
            if url == netflix_home:
                return Mock(text="netflix-home", headers={"content-type": "text/html"}, encoding="utf-8")
            path = url.removeprefix(site)
            if path in ("home", *feed_paths):
                return Mock(text=path, headers={"content-type": "text/html"}, encoding="utf-8")
            return Mock(text=article_text[url], headers={}, encoding="utf-8")

        def soup(text, parser):
            if text == "home":
                links = [{"type": "application/rss+xml", "href": path} for path in feed_paths]
                return Mock(**{"find_all.side_effect": lambda tag, **kwargs: links if tag == "link" else []})
            if text == "old-home":
                link = MagicMock(**{"__getitem__.return_value": entries[0]["url"],
                                    "get_text.return_value": entries[0]["title"]})
                return Mock(**{"find_all.side_effect": lambda tag, **kwargs: [link] if tag == "a" else []})
            if text == "google-home":
                google_links = [("products/explore-get-answers/", "Google検索に関するお知らせの一覧"),
                                (google_entry["url"], google_entry["title"])]
                links = [MagicMock(**{"__getitem__.return_value": url, "get_text.return_value": title})
                         for url, title in google_links]
                return Mock(**{"find_all.side_effect": lambda tag, **kwargs: links if tag == "a" else []})
            if text == "netflix-home":
                french_url = netflix_entries[0]["url"].replace("/ja/news/", "/fr/news/")
                links = [dict(url=french_url, title="Une actualité de Netflix"), *netflix_entries]
                links = [MagicMock(**{"__getitem__.return_value": e["url"], "get_text.return_value": e["title"]})
                         for e in links]
                feeds = [{"type": "application/rss+xml", "href": feed} for feed in foreign_feeds]
                return Mock(**{"find_all.side_effect": lambda tag, **kwargs: {"a": links, "link": feeds}.get(tag, [])})
            images = [image] if text == pictured["summary"] else []
            meta = [{"content": page_dates[text]}] if text in page_dates else []
            return MagicMock(**{"find.return_value": None,
                                "find_all.side_effect": lambda tag, **kw: meta if kw.get("attrs") == {"property": "article:published_time"} else [],
                                "body.find_all.return_value": images, "body.get_text.return_value": text})

        def parse_feed(text):
            entries = (feeds | future_feeds)[text]
            return SimpleNamespace(entries=[MagicMock(get=e.get, **e, **{"__getitem__.side_effect": e.__getitem__})
                                            for e in entries])

        # 取得先の応答と、HTMLからの文字の読み出しを置き換える。
        modules = {"requests": SimpleNamespace(get=respond), "feedparser": SimpleNamespace(parse=parse_feed),
                   "bs4": SimpleNamespace(BeautifulSoup=soup)}
        workers = {"ai_A": ("1", "missing"), "ai_B": ("1", "2", "missing"), "ai_C": ("1", "3"),
                   "service_A": ("old-link", "recent"), "service_B": ("home",), "game_A": ("mostly-old", "newer"),
                   "game_B": ("old-link", old_home), "future_A": ("published", "3"), "other_A": ("published",),
                   "mobile_A": ("dated-pages",)}
        config = {worker: {"period_h": 72, "sites": [{"name": "一覧", "urls": [
            path if path.startswith("https://") else site + path for path in paths
        ]}]}
                  for worker, paths in workers.items()}
        config["service_B"]["sites"].append({"name": "Google Japan Blog", "urls": [google_home]})
        config["service_B"]["sites"].append({"name": "Netflix", "urls": [netflix_home]})
        config["future_A"]["period_h"] = sources["period_h"]
        config["future_A"]["sites"].extend(future_sites.values())
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            Path("tools").mkdir()
            Path("tools/news_sites.json").write_text(json.dumps(config), encoding="utf-8")
            Path("data").mkdir()
            Path("data/index.json").write_text(json.dumps({"editions": [edition, previous_edition]}), encoding="utf-8")
            Path(f"data/{edition}.json").write_text(current_data, encoding="utf-8")
            Path(f"data/{previous_edition}.json").write_text(previous_data, encoding="utf-8")
            with patch.dict(sys.modules, modules), patch.object(sys, "argv", [str(script), edition, "out"]):
                with contextlib.redirect_stdout(io.StringIO()), patch.object(dt, "datetime", FixedDateTime):
                    note = runpy.run_path(str(script), run_name="__main__")["reprint_note"]

            # 日付のある再掲の断り書きだけに印を付ける（Issue #141）。
            self.assertEqual(note("本文。\n初出：\n2026年11月16日"), "初出： 2026年11月16日")
            self.assertEqual(note("※2026年4月の記事を編集して再掲載しています。"), "2026年4月の記事を編集して再掲")
            self.assertEqual(note("初出：2026-09-29"), "初出：2026-09-29")
            self.assertEqual(note("（2026年11月16日初出）"), "2026年11月16日初出")
            self.assertEqual(note("9月29日に公開した記事を再構成しました。"), "9月29日に公開した記事を再構成")
            for text in ("初出社は1月4日です。", "1月4日の初出勤に向けて", "Opus 5.6が初出です。", "2027年1月2日 記事を無断転載することを禁じます。",
                         "初出展は12月5日です。", "12月5日に発売します。動画を再編集できます。", previous_data):
                self.assertEqual(note(text), "")

            for worker, count in zip(("ai_A", "ai_B", "ai_C"), (1, 2, 3)):
                with self.subTest(worker=worker):
                    directory = Path("out") / worker
                    rows = (directory / "index.md").read_text(encoding="utf-8").splitlines()[2:]
                    self.assertEqual(len(rows), count)
                    self.assertTrue(rows[0].endswith("（本文なし）"))
                    for row, entry in zip(rows, entries):
                        self.assertIn(entry["url"], row)
                    self.assertTrue(all("（本文なし）" not in row for row in rows[1:]))
            expected = {"service_A": entries[1:2], "service_B": entries[2:4] + [google_entry] + netflix_entries, "game_A": entries[3:],
                        "game_B": [], "future_A": future_entries + entries[:3], "other_A": entries[1:2],
                        "mobile_A": dated_entries[1:]}
            for worker, candidates in expected.items():
                with self.subTest(worker=worker):
                    rows = (Path("out") / worker / "index.md").read_text(encoding="utf-8").splitlines()[2:]
                    self.assertEqual(len(rows), len(candidates))
                    for row, entry in zip(rows, candidates):
                        self.assertIn(entry["url"], row)
            self.assertNotIn("再掲か", "".join(p.read_text(encoding="utf-8") for p in Path("out").glob("*/index.md")))
            page_text = (Path("out") / "ai_C" / "ai_C-03.txt").read_text(encoding="utf-8")
            self.assertIn(f"- {picture['src']} | {picture['caption']}\n", page_text)
            mobile_index = (Path("out") / "mobile_A" / "index.md").read_text(encoding="utf-8")
            self.assertIn(" | 2026-12-05 14:00 | ", mobile_index)
            report = Path("out/report.md").read_text(encoding="utf-8")
            self.assertIn("記事ページ 14/15 本の本文を取得", report)
            self.assertIn("mobile_A: 記事ページで公開日が期間外と分かった候補を1本除外", report)
            self.assertIn("404", report)


if __name__ == "__main__":
    unittest.main()
