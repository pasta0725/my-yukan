# マイ夕刊の作り方（Claude用メモ）

- 2026-11-16 ユーザー決定：マイ夕刊（GitHub Pages の画面）は停止し、公開サイト「星餓りなのテックニュース」に集中する。index.html は公開サイトへ移るだけのページ。号づくり・点検・画像・Xの声はこれまでどおり（同じ data/ から公開サイトが作られる）。GitHub Pages は privacy.html・terms.html・rina-upload.html（YouTube API の審査用）のために止めない。

> 号づくりの担当（16本）には、`python3 -I tools/make_briefs.py WORKDIR/briefs TODAY=… WORKDIR=… NEWS=… EDITION=…` で作る担当別の指示書 brief_<担当名>.md を読ませる（spec.md と style.md から、他のカテゴリ向けの部分だけを外したもの。ルールは省かない。2026-11-14 利用枠の節約）。担当から親への返事は1行（書いた本数と問題だけ。中身はファイル）。
> gh コマンドが使えない環境（ログインできない）では、GitHub の道具（ワークフローの実行・実行の一覧・成果物の取得）で同じことをしてよい（2026-11-13 Issue #17）。

0. 号は1日2回（2026-11-10〜）：朝刊 `YYYY-MM-DD-am`（4:12開始・6:05までに push・7:00完成）と夕刊 `YYYY-MM-DD-pm`（14:22開始・16:15までに push・17:30完成）。それより前の号は `YYYY-MM-DD`。どちらも同じ予定作業の指示文で、日本時間12時より前に動いたら朝刊、後なら夕刊を作る。
   | 時刻（朝刊／夕刊） | 作業 |
   |---|---|
   | 4:12 ／ 14:22 | 号づくり（Claude） |
   | 6:10 ／ 16:20 | Xの声を集める（Grok Bot、tools/grok.md） |
   | 6:12 ／ 16:31 | 公式画像の補充（Claude） |
   | （6:41 ／ 17:04） | Xの声の取り込み1回目：2026-11-14 から停止（2回目が同じことをするため。利用枠の節約） |
   | 6:56 ／ 17:19 | Xの声の取り込み2回目と完成報告 |
1. `git pull` して最新にする。作業フォルダ WORKDIR を作り、data/index.json の号の「source_url（タブ）見出し」を1行ずつ `WORKDIR/used.txt` に書き出す。spec.md の {EDITION} は「朝刊」か「夕刊」に置き換える。
1-2. ニュース一覧と記事本文を GitHub 側で先に取る（2026-11-12〜、Issue #7。担当が自分でページを開くと許可確認が出るため）：`gh api -X POST repos/pasta0725/my-yukan/actions/workflows/fetch-news.yml/dispatches -f ref=main -f 'inputs[edition]=ED'` で動かし（1〜2分）、終わったら `git fetch origin +news:refs/remotes/origin/news && git archive origin/news news/ED | tar -x -C WORKDIR` で取り出す。担当ごとに WORKDIR/news/ED/<担当名>/index.md（候補の一覧）と <id>.txt（本文・公開日時・画像URL）ができる。取得の結果は report.md。どのサイトから取るかは tools/news_sites.json（URLを直すときはここ）。spec.md の {NEWS} を WORKDIR/news/ED に置き換える。4:30／14:40 になっても取れなければ、{NEWS} のフォルダなしで進める（担当は自分の WebSearch の結果だけ開く）。
2. サブエージェントへの指示にサイトのURLを書かない（許可確認が出るため）。担当は自分のニュースフォルダのファイルを読み、WebFetch は自分の WebSearch の結果のURLだけに使う（spec.md の How to reach pages）。`tools/spec.md` の {TODAY}・{WORKDIR}・{NEWS} を置き換えた指示で、Sonnet のサブエージェント16本を並列に動かす（本数は下の表のとおり。カテゴリの範囲は spec.md の Categories）。2026-11-07 にユーザーの希望で8カテゴリに変更。
   | 担当 | カテゴリ | 担当サイト | 本数 |
   |---|---|---|---|
   | ai_A | AI | ITmedia AI+・ITmedia NEWS | 4 |
   | ai_B | AI | Impress Watch・Publickey・日経クロステック | 4 |
   | ai_C | AI | 各社公式発表（日本語） | 4 |
   | ai_D | AI | 海外（英語）：TechCrunch・The Verge・Ars Technica・VentureBeat・Reuters と、OpenAI・Anthropic・Google・Meta・Microsoft・NVIDIA の英語の公式ブログ（spec.md の Overseas の節） | 4 |
   | mobile_A | スマホ・パソコン | ケータイ Watch・ITmedia Mobile・各メーカー公式（スマホ・タブレット・スマホのOS） | 4 |
   | mobile_B | スマホ・パソコン | PC Watch・ITmedia PC USER・窓の杜（パソコン・Windows/Mac・周辺機器） | 4 |
   | gadget_A | 家電・ガジェット | 家電 Watch・家電メーカー公式 | 4 |
   | gadget_B | 家電・ガジェット | AV Watch・GIZMODO JAPAN・マイナビニュース（オーディオ・カメラ・ウェアラブル・ガジェット） | 4 |
   | service_A | ネットサービス・アプリ | ITmedia NEWS・Impress Watch・CNET Japan | 4 |
   | service_B | ネットサービス・アプリ | 各サービスの公式お知らせ（YouTube・X・LINEヤフー・Google・Instagram・TikTok・Netflix など） | 4 |
   | game_A | ゲーム | 4Gamer.net・GAME Watch | 4 |
   | game_B | ゲーム | ファミ通・電撃オンライン・任天堂/SIE/Xbox 公式 | 4 |
   | ec_A | EC・決済 | ネットショップ担当者フォーラム・ECのミカタ・公的機関（国税庁・消費者庁など）、7日以内 | 4 |
   | ec_B | EC・決済 | メルカリ・minne・BASE・Amazon・楽天・PayPay など各サービスの公式お知らせ（フリマ・通販・キャッシュレス・ポイント）、7日以内 | 4 |
   | future_A | 宇宙・未来技術 | sorae・MIT Technology Review・日経クロステック・TechCrunch（宇宙・自動運転・ロボット・量子）、7日以内 | 4 |
   | other_A | その他 | 通信・セキュリティ・法律/規制の注目ニュース（基準は spec.md、2026-11-08に引き下げ）：ケータイ Watch・ITmedia NEWS・Security NEXT・総務省/公正取引委員会/デジタル庁の発表、7日以内 | 4 |
   | other_B | その他 | 企業・業界と半導体の注目ニュース：日経クロステック・EE Times Japan・ITmedia NEWS・Reuters、7日以内 | 4 |
   - 出力は WORKDIR/<担当名>.json（例 mobile_A.json）。build_edition.py は担当外のカテゴリの記事を外し、1日の上限（AI14・その他8・宇宙4・ほか各7）で切る。
   - 朝刊は GitHub の自動作業 codex-write.yml（2026-12-11〜、中身は Claude Sonnet 5.6・深さ high。Claude が動かないときだけ予備の Codex）、夕刊は Sonnet の助手が全担当を書く（下の「AIに任せる作業」の④）。朝刊はニュースが取れたらすぐ codex-write.yml を全担当で動かす。codexwrite/ED/<担当名>.json が無い・空・締め切りまでに出ないときだけ、その担当を Claude（Sonnet）で書く。同じ場所の <担当名>_report.md の「AIの返事」に「担当外：見出し URL」があれば（「担当外：なし」は何もしない）、どの担当も書いていない大事な話だけを合うカテゴリで1本足す（夕刊は担当の返事で同じようにする）。足す話が2本以上なら、追加の担当1本に spec.md と style.md を渡してまとめて書かせてよい。出力は WORKDIR/extra_A.json（この名前ならカテゴリが混ざっていても build_edition.py が外さない）。Codex はネット検索をしないので、ニュースフォルダにない関心の話題は拾いにくい（2026-11-14 の比較：正確さは同じ、ルールの守り方は Codex が上、深さは Sonnet が上）。
   - ユーザーが個人的に関心のある話題（Apple・Google・Xiaomi・Anker・Dreame・任天堂・SONY・GeForce NOW・ChatGPT・Claude・Grok・Muse）は積極的に記事にする（2026-11-09）。各担当が自分のカテゴリに合うものを検索で探し、build_edition.py はこれらを優先して残し、カテゴリごとに上限を2本まで超えてよい。詳しくは spec.md の Personal-interest topics。
3. `python3 -I tools/build_edition.py WORKDIR YYYY-MM-DD-am（または -pm） [重複して外すid ...]` で data/ を作る（同じ記事IDや同じ出典URLの重複・ニュース写真2枚制限・14日分の一覧を自動処理）。公式画像の補充（add_official_images.py）のあとに `python3 -I tools/place_images.py data/YYYY-MM-DD.json` で画像を本文の合間に配る（2026-11-08 ユーザーの希望）。
4. 見出し一覧を見て、同じ出来事が複数の記事に出ていれば、同じジャンルでも別ジャンルでも、外す記事の id を指定して作り直す。
5. コミットして main に push する。

## 自動で賢くなる仕組み（2026-11-10〜）
- 毎日 metrics.yml が数字を集め（ブランチ metrics）、毎週月曜の「週1回の見直し」が tools/learning/README.md の手順で週報を書き、tools/learning/params.json（カテゴリ本数・記事選びの点数・公開時刻）を少しずつ自動で動かし、大きな変更はユーザーに提案する。
- 2026-11-14〜：見直しの本体は Codex（codex-weekly-review.yml、GPT-6.2 Sol・high）。予定作業はこれを動かして待ち、ブランチ maint の maint/weekly-review.md（1行目 RESULT、その下が通知文）を読んで通知するだけ。params.json の変更は tools/weekly_review.py check が範囲・step・合計本数を確かめたときだけ push。試しは dry_run=yes（main に何も push しない）。バグは直さず提案に入れる（直すのは下の codex-fix-issues）。

## 不具合・改善点の報告（2026-11-10〜、ユーザーの依頼）
- 毎日の自動作業のAIは、作業中に不具合（失敗・食い違い・回避した問題）や改善点を見つけたら、GitHub の Issue にラベル「AIからの報告」を付けて書く：
  `gh api -X POST repos/pasta0725/my-yukan/issues -f title="[作業名] 一言の要約" -f body="何が起きたか／どう回避したか／影響／改善の提案" -f 'labels[]=AIからの報告'`
- 先に `gh api -X GET repos/pasta0725/my-yukan/issues -f labels=AIからの報告 -f state=open`（ラベル名を URL に直接書くと失敗する。2026-11-10 Issue #2） で同じ話題を探し、あればコメントを足す（`.../issues/<番号>/comments -f body=...`）。
- 仕組み（指示文・ワークフロー・ルール文書）は自分で変えず、報告だけにする。トークンや鍵の中身は書かない。日本語で書く。
- 報告は予定作業「AI報告の確認と修正」（毎日 7:43・17:43）が処理する。2026-11-14〜 本体は Codex（codex-fix-issues.yml、GPT-6.2 Sol・high）で、予定作業はこれを動かして待ち、ブランチ maint の maint/fix-issues.md（1行目 RESULT、1件1行）を伝えるだけ。結果が出なかったときは理由（ログイン切れ・時間切れ・利用上限など）も書く。1行目が RESULT: ERROR LOGIN なら AI のログイン切れで、待っても直らない（12/11〜12/24 は理由が出ず、2週間止まったままだった）。
  - 直すのは原因がはっきりした小さく安全なもの（スクリプトの小さな誤り、ルール文書の食い違い）。ワークフロー（.github/workflows）は GitHub の決まりでこの仕組みからは push できない（2026-11-20、11件が持ち越しになった）ので、Codex は直し案をコメントに書いて「保留」にし、Claude の会話で反映する。Codex が触ってしまった場合も、その件だけ外して保留にする（どの件か分からなければ全部保留）。大きな変更・ユーザーの判断が要るもの・原因不明・鍵やログインが関わるものは「保留：理由」とコメントして残す。保留中で新しいコメントが無いものは読まない（RESULT: NONE）。
  - 安全の決まり（tools/maint_issues.py）：Codex にはネットも GitHub の鍵も渡さない。変更は200行・10ファイルまで、ファイルの削除・.github/actions・鍵の扱い・この仕組み自身は変えない。Python の確認・YAML・JSON と Codex の確かめのコマンドが全部通ったときだけ main に push し、だめなら全部「保留」にする。一部だけ直したもの（partial）は直した分を push し、残りは「保留：」で開けたまま。コメントと Issue を閉じるのはワークフローが行う。指示文は tools/codex/fix_issues.md。

## Xの声（Grok Bot）
- build_edition.py writes data/x-todo.json (today's story list) every run. Commit it with the edition.
- Grok Bot reads it and returns JSON (prompt: tools/grok.md). Save with `python3 -I tools/save_x.py <answer.txt> <date>` → data/x/<date>.json, commit, push. The site merges it.
- Writing rules: tools/style.md (第2版, from 2026-11-04). Workers must read it.
- Since 2026-11-04 (no PC needed): 14:22 cloud task (Sonnet workers with effort high) 「マイ夕刊 毎日の号づくり」 pushes the edition + data/x-todo.json by 16:15. 16:20 Grok Bot routine (its own cloud PC, GitHub token) runs save_x.py and pushes data/x/<date>.json directly (fallback: mails the JSON, subject 「マイ夕刊 Xの声 <date>」, to pastachannel0725@gmail.com). 17:19 cloud task 「Xの声の取り込み（2回目）と完成報告」 imports from Gmail only if data/x/<date>.json is missing, then sends the completion push notification. Prompts: tools/grok.md.

## 公開サイト「星餓りなのテックニュース」（2026-11-07〜）
- もしもアフィリエイト（2026-11-20）：記事の "shop"（担当が買える商品だけ0〜3個。spec.md「Shop links」）から、記事の最後に Amazon・楽天・Yahoo!ショッピングの検索リンク欄（見出しに「広告」）と、記事の上に「PR」の注意書きを build_site.py が出す。site/config.json の moshimo の a_id が空のあいだは何も出ない。番号はユーザーが作った「かんたんリンク」の見本から入れる（p_id などもその見本に合わせる）。
- `python3 tools/build_site.py` が data/ の全号から site_dist/ に静的サイトを作る（標準ライブラリのみ）。Cloudflare Pages がプッシュのたびに実行して公開する（ビルドコマンド `python3 tools/build_site.py`、出力 `site_dist`）。
- 公開側のルール：ニュースサイトの写真は出さない（公式・PR TIMESの画像だけ）、Xの声は出さない、記事ごとに1ページ、sitemap.xml・feed.xml・構造化データ付き。
- 見た目は site/style.css、画像は site/assets/（Codexで生成）、サイト名やURLは site/config.json（base_url は Cloudflare のプロジェクト名が決まったら合わせる）。

## 事実の点検（手順5-2、2026-11-09〜：許可確認を出さないやり方）
ファイルに書かれたURL（refs）を号づくりのセッションで WebFetch すると、出どころが確かめられず許可確認が出ることがある。そこで2段構えにする。
1. 書いた担当が保存前に自分で点検する（spec.md の Self-check の節）。自分で開いたページなので確認は出ない。
2. 号を作ったら（build_edition.py の後）、GitHub 側で参考記事のページを取ってくる：
   `gh api -X POST repos/pasta0725/my-yukan/actions/workflows/factcheck-pages.yml/dispatches -f ref=main -f 'inputs[edition]=<号のID>'`
   （tools/fetch_refs.py：各記事の source_url と refs を最大6本取得し、本文の文字だけを factcheck/<号のID>/<記事id>.txt にして、ブランチ factcheck に push。1〜2分）
   終わったら `git fetch origin +factcheck:refs/remotes/origin/factcheck && git archive origin/factcheck factcheck/<号のID> | tar -x -C <作業用フォルダ>` で取り出す。
3. 点検役の Sonnet 4本（effort high）は、その .txt と記事を照らし合わせるだけ。WebFetch・WebSearch・curl は使わない。点検の判断は Codex と同じ（tools/codex/factcheck.md）。日本で使えるか、日本語に対応しているかは、記事に書かれた内容を一つずつ確かめる。どの参考記事も読めないときは、記事の中の食い違いだけを直す。
4. 2026-11-14〜：2. を `-f 'inputs[check]=yes'` 付きで動かすと、ページの取得のあと Codex が点検まで行う（codex-factcheck.yml、全記事を8組で同時に、合わせて5〜8分）。結果はブランチ factcheck の factcheck/ED/fixed/<記事id>.json（検査に通って直した記事だけ）と fixed/report.md、直した点の一覧 factcheck/ED/changes.md。Claude は `python3 -I tools/research_pages.py import data/ED.json WORKDIR/factcheck/ED/fixed` で取り込み、changes.md を読み、数件を .txt と照らして確かめる。report.md で「却下」「未処理」の記事と、時間内に結果が出なかったときは、3. のやり方（Sonnet）で点検する。

## Codexの調査（手順5-0、2026-11-10〜：検索の上限を避けるため）
Claudeの検索回数には1回の作業あたりの上限（約200回）があり、同じ出来事を伝える別メディア探しで使い切っていた（11/10朝刊：54本中25本が参考記事1本）。そこで別メディアと公式ページ探しは GitHub の自動作業 codex-research.yml に任せる（2026-12-11〜、中身は Claude Sonnet 5.6、予備が Codex。頼む文は tools/codex/research.md）。
1. build_edition.py の後、data/ED.json などをコミットし、git fetch → rebase して main に push。
2. `gh api -X POST repos/pasta0725/my-yukan/actions/workflows/codex-research.yml/dispatches -f ref=main -f 'inputs[edition]=ED' -f 'inputs[max_refs]=3'`（参考記事3本以下の記事が対象。6組に分けて同時に調べ、1組5分ほど）。
3. 終わったら `git fetch origin +research:refs/remotes/origin/research && git archive origin/research research/ED | tar -x -C WORKDIR`。research/ED/<記事id>.txt に別メディアと公式ページの本文（`===== URL` と `(status 200)` の行で区切り）、<記事id>.json に見つけたURL・媒体名・公式画像のURL。
4. `python3 -I tools/research_pages.py export data/ED.json WORKDIR/arts` で記事を1本ずつのファイルにし、Sonnet（effort high）8本に分けて書き足させる。各担当は WORKDIR/arts/<id>.json と research/ED/<id>.txt だけを読み、ウェブは開かない。同じ出来事を伝えているページ（status 200 で本文があるもの）から、新しい事実（数字・日付・価格・仕様・対象・背景・各社の反応・今後）を style.md どおり自分の言葉で足す。媒体どうしで食い違えば「〇〇は△△と伝えています」。使ったページだけを refs に {name,url} で足す（最大6本、source_url を先頭のまま）。別の出来事のページ・まとめサイト・転載は使わない。id・category・image は変えない。同じファイルに上書き保存。スクリプトや一時ファイルは自分の組のフォルダ WORKDIR/fill_<組番号>/ にだけ置き、共有のスクラッチパッドや他の組のファイルは使わない・実行しない（2026-11-12 Issue #14：別の組のスクリプトを実行して refs が重複した）。
5. `python3 -I tools/research_pages.py import data/ED.json WORKDIR/arts` で戻す（x-todo.json の見出し・要約も合わせる）。そのあと手順5-1・5-2へ（事実の点検は新しい refs も取得する）。
6. 2026-11-14〜：2. を `-f 'inputs[fill]=yes'` 付きで動かすと、調べたページを push したあと Codex が4. の書き足しまで行う（codex-fill.yml）。8組に分け、各組は同時に2本ずつ進める。15分は1記事の1回の実行にかける上限。結果はブランチ research の research/ED/arts/<記事id>.json（検査に通った記事だけ）と arts/report.md。Claude は `python3 -I tools/research_pages.py import data/ED.json WORKDIR/research/ED/arts` で取り込み、report.md で「却下」「未処理」の記事だけを4. のやり方（Sonnet）で書き足す。arts が無いときは4. のやり方で全部。
- Codexが締め切り（5:15／15:25）までに終わらなければ待たずに次へ進む。書き足しの取り込みは本文を置き換えるので、事実の点検より前に行う。点検が始まってから届いた結果を使うときは、根拠を確かめた追記だけを点検後の記事に足す。
- Codexが見つけた公式ページは、あとの「公式画像の補充」の1回目に渡す（`python3 -I tools/research_pages.py imgjobs WORKDIR/research/ED imgjobs/ED.json` → official-images.yml の extra）。調査結果が見つからなければ、号づくり側で実行の有無と検索の結果を確かめ、補充の1回目は extra なしで進める。公式ページを自分で検索するのは、下の手順3の2回目だけ。

## 公式画像の補充（2026-11-09〜、毎日6:12と16:31の別作業）
- 2026-11-10〜：号づくりの各担当は公式ページを検索して探さない（自動の作業では公式サイトが開けず、検索の上限を使い切ったため）。公式画像はこの補充作業が担当する。各担当は自分専用のフォルダ WORKDIR/<担当名>/ を使い、push の前に必ず git fetch → git rebase origin/main で最新に合わせる。
号づくりの中では開けない公式ページが多く、画像ゼロの記事が多かった（11/8号は49本中41本）。そこで公開後に、GitHub の実行環境で画像を集めて足す。
1. `gh api -X POST repos/pasta0725/my-yukan/actions/workflows/official-images.yml/dispatches -f ref=main -f 'inputs[dates]=<号のID>'`
   （tools/find_official_images.py：公式画像0〜1枚の記事について、参考記事の中の公式ページへのリンクをたどり、画像を集めて候補一覧の画像 sheet_NN.jpg と candidates.json を作る。公開サイトから表示できるかも確かめる）
2. `gh run download <実行ID> -n official-images` で取得。候補一覧を見て、記事に合う画像を選ぶ（顔が主役・ロゴだけ・無関係・ニュースサイトの画像は除く）。選んだ結果は {"記事id":[{"n":番号,"caption":"何が写っているか"}]}。
   製品の使用例でも、人物の顔が写真の大きな部分を占めるものは外す。
   公式画像は、記事にすでにある分も含めて1記事12枚まで。選んだ画像は記事の内容がよく伝わる順に並べる。説明文を書くときは、画像に読める製品名・催しの名前・日付があれば照らし合わせる。状態（つないだ等）や向き（前面・背面）は、はっきり見えるときだけ書き、図の数字の「おそれ」「推定」は落とさない。candidates.json の official が true の画像は、調べ物（extra）で見つけた公式ページのもの。「公式と確かめられない」という理由では外さない（内容が記事に合うかは見る）。画像のURL（src）のファイル名と年月も見て、別の製品や以前の出来事の写真を外す。製品の記事で、会社のトップページから見つかった画像は、画像の中・画像の説明（alt）・画像のURLのどれかで製品名を確かめられなければ選ばない。通販サイトの中のお店のページは、メーカー自身の店と確かめられなければ選ばない。製品の記事に、セール全体や別のキャンペーンの宣伝画像は選ばない。アプリや会社の解説記事にある個人の撮影者の写真は、公式の発表の画像でなければ選ばない。記事にあるのがニュースサイトの画像なら、同じ絵でも公式ページのものを選ぶ（公開サイトには公式の画像だけが出るため）。
3. 候補がなかった記事は、WebSearch だけで公式ページを探し（WebFetch は使わない）、{"記事id":["公式ページURL"]} を imgjobs/<号のID>.json に置いて push、`inputs[extra]=imgjobs/<号のID>.json`・`inputs[only_extra]=yes` でもう一度実行して選ぶ。
4. `python3 -I tools/pick_official_images.py candidates.json picks*.json` で号に取り込み（add_official_images.py と place_images.py も自動で動く）、コミットして push。
5. 2026-11-14〜：1. を `-f 'inputs[codex_pick]=yes'` 付きで動かすと、Codex が候補を1記事ずつ大きめの画像で見て選ぶ（1記事15秒ほど）。成果物 codex-picks に picks_codex.json（2. の形）、report.md（選んだ枚数・外した理由）、story_<記事id>.jpg。Claude は report.md を読み、選ばれた記事の story_<記事id>.jpg を数枚見て、画像と説明文が合っているかも確かめる。その後 `python3 -I tools/pick_official_images.py candidates.json picks_codex.json` で取り込む。codex-picks が無いとき、picks_codex.json が空（{}）のとき、report.md の1行目が「全件失敗」のときは、2. のやり方で自分で選ぶ。

## AIに任せる作業（GitHub の自動作業。2026-12-11〜、ユーザーの決定：ChatGPT の作業を Claude に置き換える）
GitHub の自動作業の中で、まず Claude（Claude Code、ぱすたさんの Claude のプラン、シークレット CLAUDE_CODE_OAUTH_TOKEN）が行い、Claude が動かない・失敗したときだけ予備の Codex（ChatGPT のプラン、CODEX_AUTH）が同じ作業をする。どちらもだめなら、今までどおり会話の中の Claude が行う。調べ物のほかはインターネットを使わせず、GitHub 側で取ったファイルだけを渡す。この文書と自動作業の名前に残る「Codex」は、この仕組みのこと。
- **割り振り（tools/ai_models.json が正。変えるときはこのファイルだけ直す）**：超軽い＝Haiku 5.5、軽い＝Sonnet 5.6、重い＝Opus 5.6、深さはどれも high。
  - Haiku 5.5：③公式画像の選択（1記事ずつ見て選ぶだけ）。
  - Sonnet 5.6：④記事を書く、調べ物（手順5-0）、①書き足し、②事実の点検、ショートの画面の確認（数が多く、機械の検査もあとに付く）。
  - Opus 5.6：ショートの事実確認、⑤AI報告の確認と修正、⑥週1回の見直し（間違いがそのまま公開・main に出る、回数は少ない）。
  - ChatGPT のまま：画像を作る作業（codex-images.yml：サムネ・動画のイメージ画像・サイトの飾りの絵。Claude は絵を作れない）、ChatGPT に質問する ai-ask.yml（ChatGPT の答えそのものが要る）、そのためのログインの自動更新 codex-auth-refresh.yml。
- **全部を ChatGPT に戻す**：tools/ai_models.json の engine を codex にする。
- **Claude のログイン**：ユーザーがパソコンで `claude setup-token` を実行し、出た文字列を GitHub のシークレット CLAUDE_CODE_OAUTH_TOKEN に入れる（約1年有効。毎日の更新は要らない）。確かめるのは claude-check.yml（3つのモデルを試し、RESULT: OK／FAILED）。シークレットが無い間は、今までどおり Codex が全部行う。
- Claude に渡す道具（tools/claude_run.py）：取ってきたウェブのページを読む作業はファイルの読み書きだけ（シェルなし）、調べ物は検索つき、画面の確認は見るだけ。⑤⑥は自分のリポジトリだけを読むのでシェルも使う。
| | 作業 | 動かし方 | 結果（ブランチ／成果物） |
|---|---|---|---|
| ① | 書き足し（手順5-0） | codex-research.yml に fill=yes（単独なら codex-fill.yml） | research/ED/arts/ |
| ② | 事実の点検（手順5-2） | factcheck-pages.yml に check=yes（単独なら codex-factcheck.yml） | factcheck/ED/fixed/、changes.md |
| ③ | 公式画像の選択 | official-images.yml に codex_pick=yes | 成果物 codex-picks |
| ④ | 記事を書く（全担当、2026-11-15〜） | codex-write.yml（edition、workers=全担当。朝刊だけ。夕刊は Sonnet の担当が書く、2026-11-19。入力 model・effort は予備の Codex 用） | codexwrite/ED/<担当名>.json |
| ⑤ | AI報告の確認と修正（毎日2回） | codex-fix-issues.yml | main への修正、maint/fix-issues.md |
| ⑥ | 週1回の見直し | codex-weekly-review.yml（dry_run=yes で試し） | tools/learning/reports/、maint/weekly-review.md |
- 指示文は tools/codex/（fill.md・factcheck.md・pick.md・write.md）。①②④は tools/style.md も渡す。④は make_briefs.py の担当別の指示書に、ネットなしの差分（write.md）を足したもの。
- 機械の検査 tools/codex_check.py：JSON が壊れている、id・category・image・source_url・published が変わった、画像が増減した、refs が6本を超える／取ったページ（status 200）以外のURL（点検では元の refs 以外）、必要な部品（keys・h 3〜5・stat・point・最後の rina）がない、200字を超える段落、120字を超える rina、舞台裏の言い回し、本文にURL、文字が減った（点検は2割以上）、点検で書き換えが多すぎる（6か所かつ4割を超える）ものは使わない（元のまま）。④は、ニュースフォルダにないURL・掲載済み・期間外の記事を落とす。
- どれも失敗・時間切れ・却下のときは、その分だけ今までどおり会話の中の Claude が行う（予備）。予備の Codex のモデルは入力 model・effort で変えられる（2026-11-19 から既定は gpt-6.2-sol。①②は high、③④は medium。Codex の利用枠が朝刊の途中で尽きたため、Astra をやめ、記事を書く深さを下げ、夕刊の記事は Sonnet に戻した。調べ物①の検索そのものも同じモデルで動く）。実際に使ったモデルは各実行の要約（Summary）に出る（note が Claude なら Claude、「Claude failed; Codex (spare) did it」なら予備）。共通の準備は .github/actions/codex-setup、実行は tools/codex_run.py（中で tools/claude_run.py を呼ぶ）。
- **Codexのログイン（2026-11-28〜、Issue #27）**：ログイン情報（シークレット CODEX_AUTH）は「次の更新に使う札」が1回しか使えない。どれかの作業が更新すると新しい札はその作業の中に残り、CODEX_AUTH は使い終わった札のままになって、次から全部が 401（refresh token already used）になっていた（11/16・11/27）。そこで codex-auth-refresh.yml が毎日 3:37 に、ログインをわざと更新して新しい auth.json を CODEX_AUTH に書き戻す（書き戻しにはシークレット CODEX_AUTH_WRITER＝このリポジトリだけの細かい権限のトークン、権限は「Secrets：読み書き」が要る）。ログインがいつも1日以内に新しいので、ほかの作業は自分で更新しない。失敗するとラベル「AIからの報告」の Issue「[自動] Codexのログインを更新できませんでした」が立つので、号づくり・ショートの前にこれが開いていたら Codex は使わず Sonnet の予備で進める。codex-setup はログインが2日より古いと警告を出す。
  - ログインし直すとき（2026-12-26〜、スマホだけでできる。まずこちら）：Claude の会話で `openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072` で鍵を作り、公開鍵（PEM）を base64 で1行にして codex-auth-refresh.yml の入力 pubkey に渡して動かす。約30秒でブランチ maint の maint/codex-login.txt（「実行ID 暗号文」）に使い捨てのコードが入るので、`openssl pkeyutl -decrypt -pkeyopt rsa_padding_mode:oaep` で戻してユーザーに伝える（リポジトリは公開なので、コードをそのまま書かない）。ユーザーは15分以内に https://auth.openai.com/codex/device で入れて許可する。前と同じ ChatGPT のアカウントのときだけ CODEX_AUTH に保存される。RESULT: OK のあと、「[自動] Codexのログインを更新できませんでした」の Issue を閉じる。
  - スマホの方法がだめなとき（ユーザーの作業）：パソコンで codex login → できた auth.json（Mac は ~/.codex/auth.json、Windows は %USERPROFILE%\.codex\auth.json）の中身を全部 CODEX_AUTH に貼る → パソコンの auth.json を消す（同じログインをパソコンとGitHubで使い回すと、片方の更新でもう片方が切れる。パソコンで Codex を使うなら、もう一度 codex login して別のログインにする）→ codex-auth-refresh.yml を手で1回動かし、RESULT: OK を確かめる。
- 2026-11-14 の試し（11/13夕刊）：①49本中46本採用（3本は追加なし）、②52本中38本を直した（直した点94か所）、③8本中1本に2枚、④8本とも検査に通った。

## 図解（2026-11-09〜、公式画像の補充のあと）
公式画像がない記事には、記事の事実から作った図解を付ける（ユーザーの選択。画像生成AIの絵は使わない）。
- `python3 tools/make_diagrams.py data/<号のID>.json [--specs specs.json]` → data/diagrams/<号のID>/<記事id>.png（1200×675）と記事の "diagram"。
- 2026-12-13〜（ユーザーの選択「案G」）：何も指定しなければ「文字だけ」の図（type text）。紺地に、上の段＝誰・何の話か（白）、下の段＝続きが気になるひとこと（オレンジ）を大きく出す。数字カードやキャラクターは使わない。文字は記事の visual.who / visual.hook（記事を書くときに書く。spec.md）から取り、無ければ見出しを「、」「が」「は」で切って作る。記事にない数字が入っていたら見出しから作る。一覧の小さいサムネで読めるよう、文字は左右110pxの内側。
- 作り直し：`--redo` で図がある記事だけを新しい形で描き直す（2026-12-07〜12-13 の号はこれで描き直した）。
- specs.json で型を選ぶこともできる：text（who・hook）／number（数字1〜3個）／timeline（時系列2〜5個）／compare（今まで・これからの比較）／who（対象・いつから・何が変わる・注意）／points（要点）。書き方は make_diagrams.py の先頭。記事にない数字があると、その指定は使わず自動の図にする。
- アプリと公開サイトは、公式画像がない記事でこの図を一覧の絵と記事の先頭に出す。

## 検索・発見まわり（2026-11-11）
- 共有画像（検索・Discover・Xのカード）は幅1200px以上の公式画像だけ。足りなければ図解、なければサイト共通画像（build_site.py share_img）。画像の大きさは pick_official_images.py が記録し、古い号は tools/image_sizes.py で埋めた。
- サイトマップ（更新日時つき）とニュース用サイトマップ（直近2日）。日付ページは同じ記事の一覧なので検索に出さない（noindex）。
- 号が push されると indexnow.yml が新しい記事のURLを Bing などに知らせる（鍵は site/config.json の indexnow_key、公開してよい種類のもの）。
- 記事には「年月日・時刻」と「文：星餓りなのテックニュース編集部」を表示。運営者名と連絡先は未掲載（ユーザーが決める）。
- 調査の結論（2026-11-11）：他社記事の言い換えを大量に出す形は Google のスパムポリシーの例に近い。検索に出す記事を絞るかは保留中。個人では大手ニュースアプリの媒体登録はほぼ不可。

## ドライブへの保管（2026-11-12〜、Issue #11）
- 完成動画と素材は GitHub の drive-store.yml が Google ドライブ（pastachannel0725）の「星餓りな 保管（自動）」へ移す。道具は tools/drive_store.py。鍵は GitHub の DRIVE_CLIENT_ID・DRIVE_CLIENT_SECRET・DRIVE_REFRESH_TOKEN（中身は表示しない）。
- 最初の1回だけ（ユーザーの作業）：Google Cloud のプロジェクト rina-youtube で Google Drive API を有効にし、OAuth クライアントを「テレビと入力が限られたデバイス」の種類で作り、その ID とシークレットを GitHub の DRIVE_CLIENT_ID・DRIVE_CLIENT_SECRET に登録する。GitHub の細かい権限のトークン（このリポジトリだけ・Secrets の読み書き）を GH_SECRETS_TOKEN に登録する。そのあと drive-login.yml を動かし、実行の要約に出るコードを https://www.google.com/device で入れて pastachannel0725 で許可する。
- ドライブへ上げられなくなったら（鍵の期限切れなど）、drive-login.yml をもう一度動かす。

## GitHub の容量を増やし続けないために（2026-11-12）
- 履歴は消えないので、増え続けるものは main に入れない：ショートの音声・画像・動画はブランチ work（tools/work_branch.py）、完成動画は upload-tmp。どちらも公開後に drive-store.yml がドライブへ移してブランチごと消す。
- news・factcheck・research・codexwrite のブランチは、毎週月曜 3:07 に cleanup-branches.yml が消す（次の号のときに自動で作り直される）。
- 公開サイト（Cloudflare Pages の無料プラン）の上限：1サイト2万ファイル（11月12日で約1,000、1日約100増える）と、月500回のビルド。ファイル数は週1回の見直しで見張る。
- ビルドを減らす設定（2026-11-12、Cloudflare の rina-tech-news → Settings → Build）：Build watch paths は data/*・site/*・tools/build_site.py だけ（ほかの変更では作り直さない）、Preview branch は None（main 以外のブランチでは作らない）。それまでは全部の push で作り直していて、11月12日までに約420回使っていた。
