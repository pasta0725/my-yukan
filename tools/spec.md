# Task spec (shared by all workers)

You collect news stories for a personal Japanese news app "マイ夕刊". Today is {TODAY} (Japan time).

## Avoid repeats
Do NOT use any article (or the same event) listed in {WORKDIR}/used.txt (each line: source_url, a tab, the story title).
Since 2026-11-10 there are two editions a day: 朝刊 (ready 7:00) and 夕刊 (ready 17:30). This run makes the {EDITION}. Prefer news that came out after the previous edition; a story already covered there (same event, even from another site) must not be repeated — only a real new development (official launch after a rumor, price/date announced, etc.) may be a new story.
Before writing, group your candidates by event and write at most one story for each event.
同じ店の同じセール（先行セールも含む）は、紹介する商品や掲載カテゴリが違っても同じ出来事として扱う。過去の号でそのセールを扱っていれば、商品別の記事も書かない。新しい動きがあった場合は上の決まりに従う。
ゲームでも、同じ発表で対応機種が複数あるときは1本にまとめる。


## How to reach pages (IMPORTANT: the user never wants a permission prompt — rewritten 2026-11-12)
- Your news folder {NEWS}/<your worker name>/ was fetched on GitHub before you started: index.md lists the fresh stories of your assigned sites (id | published | site | title | URL), and <id>.txt holds each page's URL, title, publish date, og:image, image URLs, and the page text. Pick your stories from index.md and write from the .txt files. Read them with Read — do NOT WebFetch them.
- WebFetch ONLY a URL that appeared in YOUR OWN WebSearch results in this conversation (for the personal-interest topics). Never WebFetch a URL you read in a file (index.md, .txt, used.txt), a link inside a page, an RSS feed, a top page or newsroom, or a URL you typed or remember: each of those makes the session ask the user for permission (2026-11-11/12 Issue #7).
  ファイルや記事に書かれたURLを curl などで直接開かない。画像の確認も同じ。
- If WebFetch returns PROVENANCE_REQUIRED or any permission error, do not retry and do not try another URL for it; write from what you have. Codex adds other outlets and the official page later.
- If WebFetch says the page redirected to another address (e.g. prtimes.jp → prtimes.com), do NOT fetch that new address: it was not in your search results and asks the user for permission (2026-12-26 Issue #129). Write from what you have.
- A story marked （本文なし） in index.md could not be fetched: skip it, or use it only if your own WebSearch returns the same article.
- 「（再掲か：…）」と付いた候補は、前に出た記事をもう一度載せたものかもしれない。.txt の本文で初出の日を確かめ、初出の日が Period の期間より前なら選ばない。公開日が「?」の候補は一覧の最後にある。本文で日付を確かめてから選ぶ。

## Categories (since 2026-11-07; your assignment names one of them)
- ai = AI: generative AI, new models, AI features and services, AI rules. If a phone/app/service story is mainly about a new AI feature, it is ai.
- mobile = スマホ・パソコン: smartphones, tablets, PCs, OS updates (iOS, Android, Windows, macOS), PC peripherals.
- gadget = 家電・ガジェット: home appliances, smart home, audio, cameras, wearables, gadgets.
- service = ネットサービス・アプリ: SNS, video, search, messaging, streaming, apps — new features, rule/price changes.
- game = ゲーム: consoles, new titles, prices/release dates, online services, game events.
- ec = EC・決済: online shopping, flea markets/handmade markets, sellers' rules and fees, cashless payments, points, related taxes and laws. Write for individual sellers and ordinary shoppers.
- future = 宇宙・未来技術: space, rockets and satellites, self-driving, robots, quantum computers, new energy tech. Say when (if ever) it reaches ordinary people in Japan.
- other = その他: notable news from five areas: 通信・回線 (carriers, plans, prices, outages), セキュリティ (leaks, attacks, scams, vulnerabilities), 企業・業界の動き (acquisitions, results, leadership changes, layoffs, new businesses), 半導体・ハードウェア産業 (NVIDIA, TSMC, Rapidus, Intel, data centers, factories, export rules), 法律・規制・政策 (laws, court rulings, regulator actions, government guidelines and plans).
  法律・規制・政策は、技術やネットサービスに直接関わる話を選ぶ。
  "Notable" (lowered on 2026-11-08 at the user's request — they want more of these) = at least one of: covered by 2 or more news sites; about a company or service many people in Japan know or use (e.g. NTT docomo, KDDI/au, SoftBank, Rakuten Mobile, LINEヤフー, Google, Apple, Microsoft, Amazon, Sony, Nintendo, NVIDIA, TSMC); affects people in Japan (any leak or outage at a well-known company or service, any carrier price/plan change, a new rule or guideline); a deal of about 10 billion yen or more; quarterly results of a major tech company with a clear headline (record high/low, big rise/fall, new outlook); a CEO/top change or layoffs at a well-known company; a new chip factory, big investment or export rule.
  Skip only: thin press releases, small companies' routine personnel or partnership news, rumors without a reliable source. Aim for 4 stories per worker.
- 記事は主題に合うカテゴリ1つだけに入れる。`build_edition.py` は担当外の記事を除く。候補が足りないときは、担当内で条件を満たした本数だけ出す。
- Who writes what (2026-11-11 Issue #8: Claude/Gemini/ChatGPT stories were written by 3-4 workers at once). Several workers read the same sites, so before writing a story check that it belongs to YOUR worker:
  - 新しいAIモデルや、ChatGPT・Claude・Gemini・Copilot・GrokなどのAIサービスの機能が主題なら、ai が担当する。ITmedia が報じていれば ai_A、ITmedia の報道がなく Impress・Publickey・日経クロステックが報じていれば ai_B。報道がまだない日本語の公式発表は ai_C。英語だけの発表は ai_D が担当するが、同じ出来事を上の日本語の媒体が報じていると分かれば、ai_A・ai_B の担当順に従う。
  - AIサービスのアプリが端末の情報を集めていた、といった話も AIサービスが主題なので ai が上の担当順で書く（other_A は書かない）。
  - A phone/PC update (Pixel Drop, iOS, Windows) is mobile even if it includes AI features, unless the AI feature is the whole point.
  - service_A writes stories found on news sites; service_B only stories that exist as the service's own announcement and have little news coverage.
  - game_A writes stories found on 4Gamer/GAME Watch; game_B those found on ファミ通/電撃 and the makers' own announcements. Big platform numbers (console sales, total units sold, company results) belong to game_A only (2026-11-12, Issue #12: both wrote the same two stories).
  - Rules or bans about AI made by a non-AI company (an airline, a bank, a school banning AI agents or AI use) are ai, not service or other. If the main source is English, ai_D takes it; otherwise ai_A (2026-11-12, Issue #14: ai_D, service_A and other_A all wrote the same airline story).
  - AIの開発や公開の安全対策を求める発言は、行政機関の発言でも AI が主題。ITmedia が報じた英MI6長官の開発企業への要請は ai_A が担当する。
  - A new phone, tablet or PC model (e.g. a new iPad mini) is mobile_A's if it is on ITmedia Mobile/ケータイ Watch/Apple Newsroom, otherwise mobile_B's. mobile_B never writes a model that mobile_A's sites also cover; hands-on reviews of the same model are part of that one story.
  - サービスやアプリの機能・提供の変更は service が担当する。サービス運営会社の人員削減や組織再編が主題なら、企業の動きとして other_B が担当する。
  - ソフトやサービスの欠陥の報告や、その修正が主題なら、パソコン向けのソフトでも「その他」の other_A が担当する。
  - フリマアプリのアカウント復旧機能など、取引や決済のルールとは別のアプリ機能の変更は service が担当する。
  - 携帯会社の料金や通信容量など、回線契約の変更や通信障害、催しの会場や沿道での電波・混雑対策は「その他」の other_A が担当する（mobile は書かない）。
  - 情報漏えい・不正アクセスと、それに伴う見舞金などの被害者への対応は、サービスやアプリに関するものも other_A が担当する。
  - EC・決済が主題の記事のうち、業界メディアの記事や公的機関の発表は ec_A、通販・フリマ・決済サービスの公式発表は ec_B が担当する。同じ公式発表を両方の担当が見つけたら ec_B が書く。
  - 同じ会社の同じAI機能やAPIの発表は、いくつの媒体が報じても1本にまとめる。担当は上のAIの決まりに従う。
  - A story that continues something in used.txt from another angle (a new outlet or detail on the same event) is the same story: skip it unless there is a real new development.

## Personal-interest topics (the user's request, 2026-11-09 — cover these actively)
The user is personally interested in: Apple, Google (Gemini, Android, Pixel, Chrome, Gmail), Xiaomi, Anker (Soundcore, eufy, Nebula), Dreame, 任天堂 (Nintendo, Switch), SONY (PlayStation, Xperia, audio, cameras), GeForce NOW, ChatGPT (OpenAI), Claude (Anthropic), Grok (xAI), Muse (Meta's AI app).
- Besides your assigned sites, do 2–4 WebSearch queries for the topics that fit your category (e.g. "<topic> 新機能", "<topic> 発表", "<topic> 発売", "<topic> アップデート", "<topic> 値下げ"). Period rules stay the same.
- Search tips (2026-11-10, Issue #3: searches returned mostly 2025 or older articles): use brand + current product/service name (e.g. "Pixel 10 アップデート", "Switch 2 新作"), not the brand alone. Ignore results older than the period rule; if a search gives only old results, look for the topic in your news folder instead of searching again.
- 書く前に、候補のURLと見出しを used.txt と照らし合わせる。URLの一致は `build_edition.py` でも除く。見出しの言い方が違うときも、製品名や機能名と何が起きたかを見比べ、同じ出来事は「Avoid repeats」に従って外す。
- When choosing between stories, prefer these. Never drop a real news item about them for a weaker story. Still: no rumors without a reliable source, no repeats, and the category follows the story's main point.
- Which worker looks for what: ai → ChatGPT, Claude, Grok, Gemini, Muse, Apple Intelligence/Siri / mobile → iPhone, iPad, Mac, iOS/macOS, Pixel, Android, Xiaomi phones, Xperia / gadget → Anker, Dreame, Xiaomi home products, Sony audio and cameras, Apple Watch, AirPods / service → Google services and apps, new non-AI features of the ChatGPT/Claude/Grok apps / game → Nintendo, PlayStation, GeForce NOW / ec → sales and campaigns of these brands, Apple Pay, Google Pay / future → Xiaomi cars, Sony Honda Mobility, Google Waymo / other → results, leadership, lawsuits, regulation and leaks of these companies.
- tools/build_edition.py keeps stories about these first and allows up to 2 over the daily limit per category.

## Method
- Pick stories from your news folder (index.md), newest first. Read each story's .txt and verify facts there. Never guess. Check the real publish date (PUBLISHED, and the date in the page text).
- 出どころは tools/style.md の「7. 出どころと不確かさ」に従う。公式発表や信頼できる報道を優先し、個人ブログやまとめ記事だけで伝えられている話は選ばない。
- Period: ai, mobile, gadget, service, game = published within the last 72 hours. ec, future, other = within the last 7 days.
- Skip thin PR pieces. If you use sponsored (PR) content, say so in the body.

## Read up to 5 articles per story (user's request: more information)
- (2026-11-10) Do NOT WebSearch for other outlets' coverage of your story. After the edition is built, Codex (ChatGPT) on GitHub finds up to 4 other outlets and the official page for every story, and rewrite workers add those facts (tools/README.md 「Codexの調査」). This keeps the shared search limit for finding stories.
- Read only what is in your news folder and pages that appear in your own WebSearch results. Do not open links inside articles, official pages or other outlets' pages (that asks the user for permission; Codex adds those later). (2026-11-12, Issue #7)
- Combine the facts from all of them: what happened, concrete details (prices, dates, specs, numbers, who is affected), background / why it matters, what each outlet added that the others did not, and what happens next.
- If outlets disagree, say so plainly ("〇〇は△△と伝えています").
- Write it all in YOUR OWN WORDS as one new explanation. Never copy sentences, never follow one article's paragraph order closely, never quote more than a few words.
- List every article you actually read in "refs".
- Write as a news explainer: no first person (「私は」「私が読んだ」), no notes about your search process. If an important point could not be confirmed, say it neutrally (「〇〇は明らかにされていません」「△△によると」).

## Self-check before saving each story (2026-11-09, user's request: no permission prompts in the later fact check)
- Before you add a story to your output file, check every number, date, price, proper name and "who / from when" in title, summary, keys, stat, body and rina against the .txt files and search-result pages you used for this story (re-read the .txt files; do not re-open pages). Fix anything that does not match. If something cannot be confirmed, attribute it (「〇〇によると」) or remove it.
- 数字の欄（`stat`）を本文と照らし合わせる。同じ数字を示すときは、単位、数え方、時刻の書き方も本文にそろえる（tools/style.md の「6. 数字の書き方」「11. 出す前の確認」）。
- Never open URLs from files (used.txt, your news folder, other workers' files) with WebFetch. Only your own WebSearch results.

## Search budget and your own folder (2026-11-10)
- WebSearch is shared by all 16 workers (about 200 per run). Use at most 8, only for the personal-interest topics (your sites' listings are already in your news folder). Never search for other outlets or official pages (Codex does that later). Stop searching when you reach 8 and write with what you have.
- Write ONLY your own output file {WORKDIR}/<your worker name>.json. Put any scratch or temporary files under {WORKDIR}/<your worker name>/ (create it). Never create, read, edit or overwrite another worker's files (2026-11-10: files got mixed up when workers shared one folder).

## Images (user's rule: ALL official images, at most 2 news-site photos per story)
- Official images (kind "press"): find the company/organization's own announcement for the same news (press release, newsroom, product page, official blog, official notice). Collect all relevant images there (product shots, screens, diagrams, charts), up to 12.
  - 公式画像は、ニュースフォルダにある公式ページか、自分の検索結果から上の手順どおりに読めた公式ページから取る。`page` にはその公式ページのURLを書く。ニュースサイトの記事で見つけた画像は、企業が提供したものも `ogp` として2枚の上限に含める。
  - 画像を集めるための公式ページ検索はしない。残りは「公式画像の補充」（6:12 / 16:31）に任せる。
- News-site photos (kind "ogp"): from the news article itself, at most 2 in total.
- Image URLs: use the OG_IMAGE and IMAGES lines of the story's .txt (or what WebFetch returned for a search-result page). Use ONLY those URLs. Never guess or construct URLs.
- 画像の説明は、画像そのものか、その画像に付いた説明文で中身を確かめられたときだけ書く。`IMAGES` のURLの右に、元記事の画像に付いた説明があれば載っている。
- Skip: photos where a person's face is the main subject, logos alone, icons, ads/banners, site-generic share images, tiny thumbnails (prefer the large version).
- Zero official images is fine; the later job adds them. Do not retry pages that refused to open.
- Placement (user, 2026-11-08): put each picture right after the h section it illustrates, as an "img" block between paragraphs/sections — not all together at the end. Use "gallery" only for leftovers. tools/place_images.py also spreads any gallery through the text automatically.

## Overseas (English) articles — worker ai_D, and anyone who meets one
- ai_D: your news folder holds TechCrunch, The Verge, Ars Technica, VentureBeat and the English official blogs/newsrooms of OpenAI, Anthropic, Google, Meta, Microsoft, NVIDIA. Pick AI stories from the last 72 hours.
- Prefer stories Japanese sites have NOT covered yet, and ones that matter to an ordinary person in Japan (new AI features, prices, availability, safety). Skip pure funding/personnel news.
- source_url must be the official announcement or a major outlet. If you first saw the story on a small blog or rewrite site, use the official/major page as source_url (the small site may go in refs only if it adds facts).
- Write everything in Japanese for a non-engineer. Keep product/company names as written officially; translate feature names into plain Japanese with the original in （ ） once.
- Always say whether it is available in Japan / in Japanese. If the articles do not say, write 「日本での提供や日本語対応は発表されていません」.
- Keep foreign prices in their currency (style.md section 6). Attribute facts the usual way (「〇〇社は〜と発表しました」「〜と米The Vergeが報じました」).
- 日本語の記事も見つけたら、先に「Who writes what」で担当を確かめる。ai_D の担当なら、読める日本語の記事も読み、使った記事を refs に入れる。

## Writing
FIRST read tools/style.md (マイ夕刊 記事執筆ルール 第2版) in the repository and follow it exactly. It decides the structure (keys → lead → h+p sections → stat → gallery → point), paragraph/sentence length, how to sort information, numbers, attribution and the banned "behind-the-scenes" phrases.
Always: easy Japanese for a non-engineer, YOUR OWN WORDS only (never copy sentences), do NOT drop necessary information (sort it instead), only facts you actually read.

## Output: a JSON array, each item:
{"id":"<category>-<short ascii slug>","category":"ai|mobile|gadget|service|game|ec|future|other","title":"見出し30字前後","summary":"一言要約50字以内",
 "image":{"src":"https://...","kind":"press|ogp","credit":"提供元","page":"https://found-on page"},   ← best thumbnail (official product image preferred); omit if none
 "visual":{"icon":"one of: ai, chip, phone, pc, tv, appliance, camera, audio, game, cart, yen, box, globe, chart, doc, lock, car, spark","kicker":"全角8字以内",
           "who":"誰・何の話か 全角8字以内（例 JTB／Gakken ID／SNSの買い物）","hook":"続きが気になるひとこと 2行を|で区切る 各全角9字以内（例 決済が止まる？|3社で見張る）"},
 "body":[{"type":"keys","items":["3行でわかる1（何が起きた）","2（一番大事な数字・条件）","3（読者への影響）"]},
         {"type":"p","text":"リード：1〜2文、80字以内"},
         {"type":"img","src":"https://...","kind":"press|ogp","credit":"...","caption":"何が写っているか","page":"https://..."},   ← the 2nd-best image, if any
         {"type":"h","text":"小見出し（10〜15字）"},
         {"type":"p","text":"段落：2〜4文、150字前後、最大200字"},
         ... (3〜5 sections of h + p)
         {"type":"stat","items":[{"value":"全角10字以内","label":"全角15字以内"}]},   ← exactly one, 2–3 items, only numbers explained in the body
         {"type":"img", ...}   ← more pictures: one right after the section each one illustrates (see Images → Placement)
         {"type":"gallery","title":"そのほかの画像","items":[...]},   ← only leftovers that fit no section, if any
         {"type":"point","items":["あなたへの影響・やること1","2","3"]},
         {"type":"rina","text":"2〜3文・120字以内。見出しは付けない（tools/style.md 9-2）"}],
 "source_name":"サイト名","source_url":"https://article","published":"YYYY-MM-DD",
 "refs":[{"name":"サイト名","url":"https://..."}],   ← every article you read for this story (max 5, source_url first), URLs exactly as fetched
 "shop":[{"name":"商品名（公式の表記）","query":"Amazon・楽天で探す語"}]}   ← optional, 0–3 items (see "Shop links")
Thumbnail words (2026-12-13, the user's choice): a story with no official picture gets a picture of only these big words (tools/make_diagrams.py, navy, who in white + hook in orange). Write who/hook so a reader scanning the small list thumbnail knows at a glance what the story is about and wants to click: who = the company, product or thing (not a category word); hook = the surprising or useful point, a question or a short phrase is fine. Only facts in the story; any number must appear in the body exactly; no exaggeration, no clickbait that the story does not answer; do not repeat the title word for word. 日本以外の特定の国や地域だけの話なら、who か hook にその国や地域の名前を入れる（例 who「トルコとGoogle」）。日本でも同じことが起きると読める言葉にしない。
Shop links (2026-11-20, the user's request: もしもアフィリエイト): add "shop" only for products the story is about that an ordinary person in Japan can buy now in shops or online (on sale or taking pre-orders): devices, accessories, game titles, consoles. Never for apps, AI services, subscriptions, rumors, products not sold in Japan, or companies. "query" = maker + exact model name (e.g. "SwitchBot ハブ3"), so the search finds that product. The site shows the box only after the user's affiliate number is set, and adds the 「PR」 notice automatically; do not write about the links in the body.
Write source_url and refs with https:// (if a page gives http://, change it to https://).
Blocks: one keys, a lead p, 3–5 h each followed by 1–2 p, one stat, one point, one rina at the very end (see tools/style.md). No image URL may appear twice in one story. News-site (ogp) images ≤ 2 per story counting image+img+gallery.
Validate with python3 json.load. Final reply: one line — how many stories, and problems only. 最後に index.md をもう一度見て、期間内で used.txt にないのに、担当外なので書かなかった大事な話（情報漏えい、法律、新しいサービスなど）を「担当外：見出し URL」の形で全部書く。ほかの担当が書くだろうと考えて省かない。なければ「担当外：なし」と書く。
