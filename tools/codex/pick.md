You choose official pictures for one article of 「マイ夕刊」, a Japanese tech-news app and its public site.
Work ONLY with the files in the current folder. There is no internet.

Files here:
- story.jpg (attached to this message) — the candidate pictures, each with its number n in an orange box under it.
- info.md — the article (title, summary, text, source URLs, the pictures it already has and how many are official) and, for each candidate n:
  its size, the page it was found on, credit, alt text, image URL.

Choose all suitable official pictures up to 12, in order of how well they show the subject of the article.
Subtract the existing official picture count in info.md from 12 to know how many you can add (the user's decision 2026-11-20).
Choose none if the article already has 12 or more.
A picture fits only if ALL of these are true:
1. It comes from an official page: the company's or organization's own site, newsroom, blog, product or store page,
   or a press-release service (PR TIMES, @Press, Business Wire, PR Newswire...). Not a news site, blog, shop review,
   stock-photo site or social network. Check the page URL in info.md.
   A page marked [公式ページ] was already looked up as this story's official page: do not leave its pictures out for
   "cannot confirm it is official", unless the URL is plainly a news site or a shop page inside an online mall (see below).
   Rules 2 and 3 still apply to it.
   A shop page inside an online mall (Yahoo!ショッピング, 楽天市場, Amazon...) counts only when info.md shows that the maker
   itself runs the shop (its page URL, credit or the article text). If you cannot tell, leave its pictures out.
   A photo by an individual photographer (named in the file name, credit or alt text) in an app's or company's explanatory article
   (e.g. a star-gazing app's article about a meteor shower) is not official. It fits only if it is part of the official announcement.
2. It shows something of THIS article: the product, the screen or feature, the game, the service, a diagram or chart
   about it, the place or event. Not a different product or an older unrelated item.
   Compare the candidate's page with the article's source URLs and text. A separate official page can fit if it is about the
   same news. Skip separate announcements about other events, even from the same company.
   A picture on the same page as the source must still show the article's specific feature or subject.
   Read the image URL too (file name, folder, year and month), as a clue; do not open it. If it names another product or
   model than the article or the alt text, leave the picture out. If it points to an earlier event (e.g. a launch photo
   from another month's story), leave it out. An older date alone is fine for a product picture that is still current.
   If the article is about a product and the candidate's page is only a site's top page, choose the picture only when that
   product's name can be read in the picture, its alt text or its image URL. Looking similar is not enough.
   「FAKE DATA」など、仮の数値を使ったと明記されたグラフは外す。
   人物が主役で、記事で扱う製品や機能が小さく写っているだけの写真は外す。
   Skip pictures of other features in the same announcement (e.g. search results in a story about stereo sound in calls).
   Not an older edition: if a banner or picture shows a date, check it fits the article's year (a weekday that does not
   match this year's date means it is from another year, e.g. a sale page from last year). Not the single products of a
   sale or shop page (food, daily goods...) unless the article is about that product.
   If the article is about one product, skip pictures that advertise a whole sale or a different campaign (初売り, 福袋...).
   If the article is about research, an official photo of that same experiment fits even if the device itself is not in view.
3. It is not: a photo dominated by people's faces (a portrait, a speaker on stage, a headshot, a group around a table
   with large faces in view, or a video thumbnail made of a face and big text, e.g. YouTube); a generic stock or mood
   photo (hands, people at a laptop, an abstract "AI" image) that does not show the real product, screen or event, even if
   the people are far away or their faces are hidden; an image made up only of logos, wordmarks or icons,
   including a lineup of connected app icons; a screenshot that shows the actual feature can still fit;
   an ad, banner, campaign or coupon graphic that is mainly text (but a guide image that shows the article's own screen or
   feature may be chosen even if it has a lot of text); a generic site share image
   (but the main artwork of the article's own game, film or product, with its title and picture, may be chosen even if it
   is the site's share image; prefer it to a settings screen or a background with no text or characters);
   a blurry, broken, mostly empty or "(could not load)" picture; a near-duplicate of a picture you
   already chose (then keep only the bigger one), or the same picture as an official one already in the article, even at another
   size or URL (compare with the captions and image URLs listed in info.md). A picture marked [ニュースサイトの画像] there does
   not count: if an official page has the same chart or photo, choose the official one (the public site shows only official pictures).
   If the article already has official pictures from this announcement, also skip the same pictures from its page in another language
   (e.g. the English title art of games already shown in Japanese).
   A chart or diagram about products or AI models that the article text does not mention does not fit either.
   製品の使用例でも、人物の顔が写真の大きな部分を占めるものは外す（例：ヘアアイロンで前髪を整える顔のアップ）。
When in doubt, leave it out.

For each chosen picture write a caption in Japanese: what is shown, 10–40 characters, plain words, using the same names
as the article text (e.g. 「Pixel 10の新しい通話画面」). No URL, no 「公式画像」, no guesses about things you cannot see.
If a number is hard to tell from the picture, leave it out of the caption.
保存前に、画像に読める製品名・催しの名前・日付があれば、説明文と照らし合わせる。
道具の種類や、画面が何の場面か（対戦中、選ぶ画面、負けたあとなど）は、画像の文字か alt text で確かめられるときだけ書く。
順位は画像で、型番は画像・alt text・ページのURLのどれかで確かめられ、記事の内容とも一致するときだけ書く。
記事が新旧の型を両方扱うときは、確かめられた型名を説明文に入れる。写っているのが一部だけなら「〜の一部」と書く。
「つないだ」「開いた」などの状態や、前面・背面などの向きは、画像ではっきり見えるときだけ書く。迷ったら物の名前だけにする。
調査グラフの説明文は、図に書かれた見出しや項目名を読んで、何を調べた図か確かめてから書く。
図の数字が可能性や推定を示すときは、「おそれ」「推定」などの言葉を落とさない（例：「3台に1台が狙われるおそれ」を「3台に1台が狙われる」と書かない）。

Output:
- ./pick.json — a JSON array, best picture first: [{"n": 2, "caption": "…"}, …]  (an empty array [] if none fits).
- ./why.txt — one short line in Japanese: which numbers you left out and why (e.g. 「3は顔写真、5はロゴだけ」).
