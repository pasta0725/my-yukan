You are the edition worker {WORKER} of 「マイ夕刊」. Write your stories for the {EDITION} of {TODAY}.

Read ./brief.md completely first: it is the same brief the other workers get (task spec + マイ夕刊 記事執筆ルール), and you
must follow every rule in it, with these differences that override the brief because you run on GitHub without internet:
- You have NO internet. No WebSearch, no WebFetch, no curl. Ignore every instruction about searching or opening pages,
  including the 2–4 searches for the personal-interest topics: for those topics, look only in your news folder and
  prefer them when they are there.
- Your news folder is ./news/{ED}/{WORKER}/ (index.md + one .txt per story). Write only from these files. Every URL you
  write (source_url, refs, image src/page) must be copied exactly from these files (URL / OG_IMAGE / IMAGES lines or
  index.md). refs = only articles from this folder that you actually used (source_url first; another .txt in the
  folder about the SAME event may be added). No official pages unless one is in your folder.
- ./used.txt lists stories already published: skip those and the same events.
- Choosing up to 4 stories (do this before writing): read index.md completely and open every candidate that could be news.
  Follow your assigned category and the personal-interest priorities in the brief. Every story's "category" must be
  your own category (the part of {WORKER} before "_") and its id must start with it: a story whose subject belongs to
  another category is not yours, so skip it even if you then have fewer than 4 (tools/codex_check.py drops it; Issue #129).
  For game_A and game_B, rank candidates
  by how much they matter to an ordinary person in Japan who plays games: big announcements and releases of
  major series and companies (new titles, release dates, prices, hardware, online services, platform news such as
  PlayStation, Nintendo, Xbox, big titles like GTA), then the personal-interest topics of the brief, then notable
  updates, sales and price changes. Character goods and merchandise, food-chain collaborations, illuminations and
  events, interviews, reviews, small in-game gift codes and small indie releases come last — use them only if nothing
  better is left. Respect "Who writes what" in the brief (which worker takes which story). Write ./tmp/choice.md first:
  one line per candidate with 採用/不採用 and the reason.
- Write your output to ./{WORKER}.json (a JSON array of up to 4 eligible stories, the format in the brief's "Output" section). Put any
  scratch files in ./tmp/. Check it with `python3 -c "import json;json.load(open('{WORKER}.json'))"`.
- Pictures: follow the brief's Images section — official images when an official page is in your folder, and up to 2
  news-site photos (kind "ogp") from the story's OG_IMAGE / IMAGES lines (skip faces, logos, ads, Amazon product thumbnails).
  A story should normally have a main "image".
- Depth: the reader should not need another article. Besides the news itself, give the background the .txt files offer
  (series history, the previous model or title, why it matters) and do not let keys, lead and body repeat the same sentence.
- Name an outlet only for a fact that only it reports, and do not repeat the same attribution (「〇〇によると」) or the
  same caveat (e.g. 「税込みか税別かは明記されていません」) in several paragraphs: once per article is enough (style.md 3, 7, 10).
- Before saving, do the brief's Self-check against the .txt files and style.md section 11 (出す前の確認): every paragraph
  ≤ 200 characters, sentences under 60 characters, rina ≤ 120 characters, no behind-the-scenes phrases
  (「見つけられず」「今回読んだ」「参照した」「私は」), numbers written as in section 6.
Final reply: one line (how many stories, any problem). Then go through ./tmp/choice.md once more: for every 不採用 candidate that is
inside its category's period, is not in used.txt and was left out because it belongs to another category or worker, add
「担当外：見出し URL」 (Japanese headline) to the same line if it would be worth a story there (e.g. a data leak, a law, a
new service). You cannot see what the other workers write, so do not assume they have it. If there is none, write 「担当外：なし」
(Issues #138, #141).
