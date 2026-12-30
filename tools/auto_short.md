# 夕刊から1本、自動でショートを作る（2026-11-10〜、ユーザーの依頼）

ユーザーの確認なしで毎日1本。夕刊（data/<今日>-pm.json）の記事から選んで作り、21:00 に予約公開する。
予約公開までの間にユーザーが止められるよう、アップロードしたら必ず通知する。手で「この記事を動画にして」と頼まれたときも、選ぶ手順以外は同じ。
作り方の決まりは rina-shorts / rina-youtube-publish スキルと tools/shorts_rules.md・metadata_rules.md・thumbnail_rules.md がもと。この文書は「自動でやるときの順番と、人の代わりの確認」。

## 時間割（日本時間）
| 時刻 | やること |
|---|---|
| 17:36 | 開始（夕刊の完成 17:30 の後）。リポジトリは毎回 GitHub から新しく clone する |
| 〜18:00 | 記事選び・台本・事実確認 |
| 〜19:30 | 読み上げ・画面・締めの話す動画・書き出し・サムネ・項目 |
| 〜20:30 | 自動の確認（下の「人の代わりの確認」）をすべて通す |
| 20:30まで | 予約公開でアップロードし、ユーザーに通知（公開は params.json の publish_time、初期値 21:00。07:00・12:15 なら翌日のその時刻。今日の時刻がもう近い・過ぎていれば「今から60分後」） |
| 20:30 を過ぎても確認が通らない | アップロードしない。理由を通知して終わる |

## 次の1本だけの試し：縦画面の作り方（2026-12-30 ぱすた「次に作る動画、これに従ってみて」）
**状態：まだ使っていない**（使ったら、投稿のあとこの行を「使った：<名前>・<動画ID>」に書き換えてコミットする。使ったあとは、ぱすたが続けると決めるまで今までの画面に戻す）。自動でも手作りでも、次の1本はこの節を守る。ほかの決まりとぶつかる所はこの節が優先。
- **やること**：short.html の最後の </body> の直前に `<script src="../_template/tate.js"></script>` を1行足す。吹き出し・小さいりな・背景・字幕・図解の大きさがこの作り方に切り替わる。場面（scenes）は今までどおり書く。short.html の中で吹き出し・背景を描き直さない。
- **置き場所**：見せたいものは1つにしぼり、y 200〜1350 に大きく置く（図解は自動で y 300〜1010、字幕の吹き出しは y 1050〜1325）。y 1350 より下（チャンネル名・題名）と、x 880 より右で y 1050 より下（ボタン）には小さい文字を置かない。大きな文字は少しかかってもよく、よけるために小さくしない。
- 数字の範囲は目安。中に小さくまとめず、写真と背景は画面いっぱいに広げる（写真のある場面は bg(u) の代わりに、写真を画面いっぱいに敷いてゆっくりズームしてよい）。
- **サムネにするコマ（0秒）**：題名などの字は上下 200px より内側（y 200〜1720）。一覧では上下が約 180px ずつ切れる。
- **小さいりな**：主役でない場面は小さめで左下（自動）。大きいりなが話す2文目と締めは今までどおり。
- **動き**：画面のどこかがいつも動いているようにする（背景は自動で動く）。文字が中心の場面は文字を大きく動かして出す。数字と大事な所は大きくするか色を変える。写真も止めずズームや横移動を付ける。
- **背景の色**：場面が替わるたびに、がらりと変わる（自動）。背景に直接置く文字は紺か、白い札の上に置く。pal.js は変えない。
- **確かめる**：preview の一覧で、図解と吹き出しが重ならないか、背景の上の文字が読めるかを見る。うまく描けないときは script の1行を外せば今までの画面に戻る（外したら理由を通知に書く）。
- **通知に1行足す**：「画像の作り方を試した1本です」。shorts_log.csv のメモにも「縦画面の試し」と書く（再生数を後で比べるため）。

## 1. 記事選び（YouTubeで見られそうなもの）
- **最初に channel/next_short.json を見る**：date が今日なら、点数で選ばずにその article_id の記事を作る（ユーザーの指定。通知の「選んだ理由」は「あなたの指定」）。使ったら date を null に戻してコミットする（1回限り）。ユーザーが「この記事を動画にして」と言ったときも、Claude はここに書けばよい。
- 点数と公開時刻の値は tools/learning/params.json の shorts（selection_points・category_bonus・publish_time）を使う。週1回の見直しが少しずつ調整する（下の数字は初期値）。選んだ記事の点数の内訳は channel/shorts_log.csv のメモに書く（見直しで使う）。
- 候補はその日の夕刊と朝刊の全記事（朝刊の大きな話を逃さないため。2026-11-14）。点数の高い順に1本：
  - 誰でも知っている会社・製品（Apple・Google・OpenAI・Anthropic・任天堂・SONY・Microsoft・Amazon・メタ など）＋3点
  - 新製品・新機能・料金の変更・発売日など「自分に関係がある」話＋2点、多くの人に影響する事故や流出＋2点
  - 画面に出せる公式の画像や動画がある＋2点（ない話は絵で持たない）
  - 数字で言い切れる（価格・倍率・人数・日付）＋1点
  - 参考記事が2本以上ある（research/<号>/ か refs）＋1点。1本だけなら選ばない
  - 「えっ」となる驚きがある（初・最大・歴代1位・辞任や撤退・大幅な値下げや値上げ・常識が変わる）＋2点（surprise）
  - 地味・先の話・一部の人だけの話は−3点（niche_or_later）：一部の機種だけの小さな更新、1〜2年以上先の予定や実験、特定の地域だけ、海外だけで日本では使えない、など（2026-11-13 ユーザー指摘：Xperiaの更新は「どうでもいい内容」で142回、JRの改札（2027年の体験）は15回。伸びたのは NVIDIA CEO辞任・Claude・OpenAI・ゼルダ歴代1位などで約1000〜1250回）
  - **一言で「何それ気になる」と言い切れるか**（2026-11-17）：記事を「この＋人・物」＋意外な結果（理由は伏せる）の一文にしてみる（shorts_rules.md 構成1「言い切りの作り方」）。落差のある一文が作れない記事は、点数が高くても後回しにする。
  - 最後に「知らない人がスクロール中に止まるか？」を自分に問う。止まらないと思う記事は点数が高くても選ばない。迷ったら、伸びている他のショート（git fetch origin metrics の competitors/ の最新）で同じ会社・話題が伸びているかを見る
  - 直近7本（channel/shorts_log.csv）と同じ会社・同じ話題は−3点。政治・規制の賛否が分かれる話、事件・事故の被害者が中心の話は選ばない
- 選んだ理由（点数の内訳）を作業メモに残し、通知に1行で書く。

## 2. 作る
- 順番（2026-11-10 Issue #4）：台本 → **事実確認（下の「人の代わりの確認」3、codex-short-factcheck.yml）を読み上げの前に通す** → 読み上げ → 画面。夕刊の言い回しや「りなの見方」をそのまま台本や締めに使わない（言い過ぎ・誤解が残りやすい）。つかみは25字前後まで（Leda の速さで約4秒）。shorts_rules.md の構成1に沿って、資料で確かめられる意外な事実を短く言い切り、理由や正体は詳しい要約で明かす。
- rina-shorts スキルの手順どおり（構成・吹き出し・声 Leda・息継ぎなし）。
- **short.html は必ずひな形 shorts/_template/short.html をコピーして始め、場面（scenes）だけ書き足す**（2026-11-18：字幕の改行の決まり・特大テロップ bigTelop・縁取りはひな形にだけ入っている。前のショートの short.html を丸ごとコピーすると古い作りのままになる）。構成の見本は shorts/rina_gpt62（spec.json・short.html の場面）。ただし「1分でまとめます」の大きさと背景は shorts_rules.md の構成2が正（gpt62 は直す前の近い構図・頭の上のロゴ）。shorts/rina_newfmt_trial は 11-16 の古い試作（0秒に顔）なので見本にしない。
  - 流れは「掴みの強い事実の言い切り → 大きいりなの「このニュース、1分でまとめます」（指1本のポーズの使い回し・前の大きさ。背景は一面にニュースの関連映像、りなの頭の上には何も出さない）→ 詳しい要約 → ネット上の声（data/x/ED.json のその記事の分から2〜3件を要約、名前は出さない。無ければ省く）→ 冒頭につながる締め」（2026-11-17 ユーザー決定。shorts_rules.md 構成）。宣言は指1本のポーズの使い回し（spec の行に "fixed_wav": "channel/rina_intro/60s.wav"、2026-11-17 ユーザー）。{SEC} の計算はしない。
  - 0秒は「冒頭でいちばん掴みが強い映像」（本物を優先し、本物が無いときだけ生成。画面いっぱい。秒ごとの型は shorts_rules.md 構成の「秒ごとの型」）＋特大テロップ（掴みの一言）の2つだけ。りなは0秒に出さなくてよい。2文目（「このニュース、1分でまとめます」、指1本のポーズの使い回し）の行（場面 hook）に "big": true で大きいりなが話す（2026-11-17。数値と生成画像の注意は shorts_rules.md 構成1）。
  - 最後は冒頭につながる一言で締め、spec に "tail_logo": 0（ロゴ画面なし、声が終わって0.15秒で終わる）。動画全体は55秒前後・最大60秒（超えると short_plan.py が終了コード4、"whole": true。台本を削る）。
  - longcat/jobs.json は hook と verdict の2つ（hook＝2文目は表情を変える言葉を入れる。例 "She leans slightly toward the camera with a curious, playful look, eyebrows raised, as if asking the viewer a riddle."）。
- 事実は夕刊の記事・research/<号>/<id>.txt・factcheck/<号>/<id>.txt の本文で確かめる（ウェブは開かない。足りなければ fetch-to-branch.yml で取ってくる）。数字は2つ以上の記事で裏を取る。
- 台本ができたら読み上げの前に `python3 tools/short_plan.py --check-captions shorts/<名前>/spec.json` を実行する。吹き出しで改行されそうな言葉が出たら、短い言い回しにできるか確かめる。実際の改行は書き出し前に check_fit で確かめる。
- 読み上げは台本全部を1回でまとめて作り（15文を超えるときだけ2回）、split_tts.py で分け、check_split.py で1文ずつ文字起こしして切れ目を確かめる（short-voice.yml が自動で行う。2-2）。1文だけの作り直しは前後の文と一緒に頼む。読み直しを入れても同じ動画で1日3回まで（Gemini の無料枠は1モデル1日10回。2026-11-12 の試験で12文を1回で作って正しく分けられた）。モデルは gemini-3.8-flash-tts だけを使い、別のモデルに切り替えない（声の感じが変わるため。2026-11-12 ユーザー決定）。読み間違えやすい数字はひらがな。
- つかみと締めの話す動画は longcat-colab.yml（Colab を最大20分借り直し、だめなら自動で Modal）。**必ず Colab から**（ユーザーの決まり、2026-11-16 再確認）：longcat_wait / wait は既定の20のまま動かし、0（Modal だけ）にしない。0にしてよいのは、同じ動画づくりの中で Colab の段が実際に止まった（30分以上進まない、Issue #23）ときの作り直しだけ。
- **short.html から使う画像は shorts/<名前>/img/、動画は shorts/<名前>/vid/ に置く**。media/ を直接指すと、手元では見えても書き出しで抜けて無地になる（Issue #123）。
- **素材の置き場（2026-11-12〜、ユーザー決定）**：音声・画像・動画は main に入れず、使い捨てのブランチ work に置く（main の履歴は消えずに1日約18MBずつ増えていたため）。読み上げ（tts.yml）と公式画像（fetch-media.yml）の結果は自動で work に入る。手元に取るのは `python3 tools/work_branch.py get narration/<名前> media/<名前>`、自分で作った音声・画像（longcat の入力、サムネなど）を置くのは `python3 tools/work_branch.py put <ファイルやフォルダ>`。longcat-colab.yml と youtube-upload.yml は work からも読む。100MB を超えるファイルは GitHub が受け付けないので、put は入れずに「failed: too big」と出す（ほかのファイルは入る）。main の .gitignore がこれらを main に入れないようにしている。台本・spec.json・short.html・lines.json・urls.txt など文字のファイルは今までどおり main。
- サムネは codex-images.yml（ChatGPT の利用上限に当たったら、上限が終わるまで最長90分待って自分でもう1回作る。先にほかの作業を進め、公開の15分前までは待つ。RESULT: FAILED のときと、間に合わないときだけ手元で合成し、合成したことを Issue に書く）、項目は metadata_rules.md、字幕SRTと英訳も作る。

## 2-2. 分担（利用枠の節約、2026-11-14 ユーザーの依頼。品質は変えない）
- **親（この作業の本体、Opus）がやること**：記事選び、台本、場面の設計（short.html の絵・図解・レイアウト・色）、サムネの案と主コピー、タイトル・概要欄・固定コメントの質問、確認で出た問題の判断と直し方の決定。
- 決まった手順は **GitHub の自動作業（AI なし。事実と画面の確認だけ Claude、予備が Codex。2026-12-11〜）** が行う。サブエージェントは使わない。親は「動かす → `gh run watch <ID>` で1回待つ → 結果の1行目（RESULT: OK／LOOK／FAILED）と「- LOOK 場所｜何が｜…」の行だけ読む」。ログやファイルは、直すのに要る部分だけ見る。結果はその実行の要約（`gh run view <ID>`）と、ブランチ checks の checks/<名前>/ に出る（`git fetch origin +checks:refs/remotes/origin/checks && git show origin/checks:checks/<名前>/<ファイル>`）。
- 動かし方：`gh workflow run <ファイル> -R pasta0725/my-yukan --ref main -f name=<名前> …`（--ref main が要る）。実行IDは `gh run list -R pasta0725/my-yukan -w <ファイル> -L 1`。
  1. **事実**（台本ができたら、読み上げの前）：spec.json と channel/meta/<名前>.json（まだならタイトル・概要欄の案）を main に push → codex-short-factcheck.yml（refs=<号>/<記事ID> を空白区切りで（shorts/<名前>/refs.txt に書けば省ける）、extra=fetched:<パス>（fetch-to-branch.yml で取った元記事・公式ページ。資料に無い数字は LOOK になるので、使った元記事は必ず渡す））→ facts.md。narration/<名前>/lines.json は手元に置き、事実確認を通った台本にそろえてから手順2で main に push する。main に入れた時点で tts.yml が読み上げを始める。
  2. **声**：narration/<名前>/lines.json を main に push（tts.yml が自動で読み上げる）→ short-voice.yml（lines=narration/<…>/lines.json）。音声を待ち、1文ずつに分けて文字起こしまで行う → voice_<フォルダ>.md（今日この動画で使った読み上げの回数も出る）。LOOK の文だけ、前後の文と一緒に narration/<名前>_fix<N>/lines.json で作り直す（1日3回まで。上限を超えるときは short-voice が tts.yml を動かさない）。どの音声を使うかは short-build が決める（台本の say と同じ文のうち新しいもの、check で LOOK でないものを優先。行に "wav": "<パス>" を書けば固定）。
  3. **書き出しと確認**：**short-build の前に preview で要所のコマを見て、check_fit（改行の決まりを含む）が0件になってから全体を書き出す。作り直しは1〜2回を目標**（2026-11-18〜。ショートのフォルダで `node ../_template/preview.js` → preview/sheet_NN.png・preview/fit.txt。素材は work_branch.py get で取る。plan.js がまだ無いときは short-build.yml の「audio and timing」と同じく short_auto.py assemble → short_plan.py で作り、work/plan.js をショートのフォルダにコピーする。口の動きに pyopenjtalk が要る（無ければ pip で入れる）。台本の say が約410字で約56秒、約430字で60秒を超えた（2026-11-24））。spec.json・short.html・（つかみと締めの大きいりなの）longcat/jobs.json・channel/meta を main に、画面の画像と channel/thumbs/<名前>.jpg を work に置いてから short-build.yml（refs は 1 と同じ。追加の資料は 1 の事実確認で extra に渡す）。中で 音声のつなぎ → short_plan.py → 長さと無音 → つかみと締めの話す動画（longcat-colab.yml。音声が変わったときだけ。Colab を最大20分、だめなら Modal）→ 大きいりなのコマ（場面 intro・verdict と "big": true の行） → check_fit.js → render_par.js → 声（check_voice.py）・画面（Codex）・事実（Codex）を行い、全部の LOOK を build.md にまとめる。plan.js と字幕（channel/captions/<名前>_ja.srt）は自動で main に入る。完成動画は work の final/<名前>.mp4、1秒ごとのコマ一覧は final/<名前>_sheets/。直したら short-build をもう一度。
  4. **投稿**：build.md が OK（LOOK は親が問題なしと判断したものだけ）なら short-upload.yml（publish_at、comment、log=shorts_log.csv の1行（動画IDの所は {ID}））。upload-tmp への配置・youtube-upload.yml・記録の追加までを1回で行い、upload.md の「ID:」の行が動画ID。公開15分後のサムネ確認（short-thumb-check.yml、違えば入れ直す → thumb.md）も自動で始まる。試すときは dry_run=yes（何も上げない）。
- **予備（自動が動かない・FAILED のとき）**：従来どおり個別に動かす（tts.yml → split_tts.py・check_split.py → short_plan.py → longcat-colab.yml → check_fit.js → render_par.js → voice-check.yml・codex-frame-check.yml → upload-tmp・youtube-upload.yml）。そのときは決まった手順を Sonnet の実行役（effort high）に任せてよい（親への返事は OK か LOOK の1〜3行だけ、台本・場面は変えない）。画面・事実が FAILED（Claude も予備の Codex も答えなかった）のときだけ、作った本人ではない Sonnet のサブエージェント（effort high）で同じ項目を確かめる。
- **Claude の利用枠を減らす読み方・待ち方**（2026-11-18 ユーザーの依頼。手作りの1本で約46万〜49万トークン・操作180〜250回を使っていた。多くは作り直しのたびに長い記録や画像を読み直す分）：
  - 結果は1行目の RESULT と「- LOOK」の行だけ読む。ジョブの記録（gh run view --log）は丸ごと読まず、grep で必要な行を20行までに絞る。
  - ルールの文書・short.html・spec.json は最初に1回読んだら読み直さない。直すときは直す所だけ（Edit や python の置き換え）。
  - 1秒ごとのコマ一覧は小さめ（1コマ幅216px）で1回見て、指摘や気になる時刻だけ拡大して見る。同じ一覧を何度も見ない。
  - 最初の preview で、改行やはみ出しと一緒に、同じコマに札やラベルが多すぎないかも「画面と字幕」の決まりに沿って見る。画面の直しは preview（要所のコマだけ、数秒〜2分）で確かめてから short-build を1回。直すたびに short-build を回さない。作り直しは1〜2回を目標にする。
  - 待つときは gh run watch を1回（Bash の run_in_background）。数十秒ごとに状態を確かめない。
  - タイトル・概要欄・英訳・字幕のような決まった形の文章は、手作りの回なら Sonnet のサブエージェントに任せてよい（自動ショートは今までどおり親が書く）。
- 素材のブランチを試しに戻すとき（公開済みの動画）：short-restore.yml（name）でドライブの zip を work に戻せる。

## 3. 人の代わりの確認（全部通ったときだけ投稿）
1. **声**：short-build.yml の中で自動（単独なら voice-check.yml。tools/check_voice.py）。似ている度合いは「調整後」（表記の違いを除いた similarity_adjusted）で0.95以上。そのままの数字は、製品名をカタカナで読ませると0.95を下回りやすい（2026-11-13 Issue #19）。出てきたずれ（1字でも）は全部、台本の say と見比べて理由を書く（2026-11-10 の試験：読み違い「ようとうかん」は1字のずれ、外した文の切れ端「料金は2倍です」は台本にない声として出た）（数字・英語の書き方の違いは問題なし。読み違い・切れ端・抜けは直して作り直す）。
2. **画面**：short-build.yml の中で自動（単独なら codex-frame-check.yml）。単独で動かすときは、完成動画を upload-tmp か work に置き、name・video（work:<パス> か upload-tmp:<ファイル>）・script（空なら shorts/<名前>/spec.json）・thumb（空なら work の channel/thumbs/<名前>.jpg）で動かす。Claude Sonnet 5.6・effort high（2026-12-11〜、ユーザーの決定。割り振りは tools/ai_models.json。Claude が動かないときだけ予備の Codex gpt-6.2-sol。使ったモデルは結果に出る）が1秒ごとのコマと字幕の切り替えごとの原寸の切り出し・サムネを見て、吹き出しが空、改行、はみ出し、YouTube の画面との重なり、誤字、サムネの誤字と幅168pxでの読みやすさを点検する。字幕は AI に書き写させ、改行・空・台本との字の違いは決まりどおり機械でも判定する。結果はブランチ checks の checks/<名前>/frames.md（1行目が RESULT: OK / LOOK / FAILED、LOOK は「- LOOK 時刻｜何が｜どこ｜内容」。ジョブが緑なのは OK のときだけ）。指摘は直して、もう一度動かす。FAILED（Claude も予備の Codex も答えなかった）のときだけ、従来どおり1秒ごとのコマ一覧を作った本人ではない Sonnet のサブエージェント（effort high）に見せて、同じ項目で点検させる。
3. **事実**：Claude Opus 5.6・effort high（2026-12-11〜、ユーザーの決定。割り振りは tools/ai_models.json。Claude が動かないときだけ予備の Codex gpt-6.2-sol）が、台本（say と show）・字幕・タイトル・概要欄・タグ・英語の項目の数字・日付・固有名詞・「誰が・いつから・誰に」・報道か発表かを、参考記事の本文（夕刊の記事、research/<号>/<id>.txt、factcheck/<号>/<id>.txt、extra の元記事）と照らす（codex-short-factcheck.yml、tools/codex/short_factcheck.md。short-build.yml の中でも動く）。資料と違う・資料に無い・場所によって食い違う・言い過ぎは LOOK。結果は checks/<名前>/facts.md（「- LOOK 場所｜何が｜正しい値｜出どころ」）。「資料に記載なし」は、元記事で確かめられれば問題なし（そのときは codex-short-factcheck.yml を単独で動かし、extra に元記事を渡して確かめ直す）。FAILED のときだけ従来の Sonnet。
4. **文字のはみ出しと改行**：short-build.yml が書き出しの前に自動で行う（手でなら、ショートのフォルダで `node ../_template/check_fit.js`、または preview.js が一緒に行う）。カードやアイコンの枠から出た文字を OVERFLOW、字幕の改行の決まり（shorts_rules.md「画面と字幕」）に合わない所を BREAK で全部出すので、0件になるまで直す（2026-11-13、「11/17」がカレンダーの絵からはみ出していたのを、コマの点検でも見逃した）。図形の中に置く文字は text(…, maxw) で幅の上限を渡し、自動で縮める。
5. **長さと無音**：動画全体が60秒以内（目安55秒前後。"tail_logo": 0 の spec。古い作り方の spec では登場のあと話し終わりまで60秒以内）、0.6秒以上の無音が台本の切れ目以外にない（short-build.yml が自動で確かめる。tools/short_auto.py silence）。
6. サムネの文字の誤字と、幅168pxに縮めても読めるか（2 の codex-frame-check.yml で一緒に見る）。
7. **大きいりな（つかみ・締め）は必ず話す動画**（2026-11-16 ユーザー指示）：short-build.yml の「big presenter frames」に「大きいりなの話す動画がない」の LOOK が1つでも出たら投稿しない。その場面だけ longcat-colab.yml を作り直し（待ち時間は既定の20分のまま＝まず Colab、だめなら自動で Modal）、short-build.yml をもう一度動かす（最大2回）。それでも作れなければ投稿せず、理由を通知する。立ち絵に口を描く代わりの方法で投稿しない。

## 4. 投稿と通知
- short-upload.yml（2-2 の 4）を name・publish_at（例 2026-11-10T21:00:00+09:00）・comment・log で動かす（中で upload-tmp に置き、youtube-upload.yml を動かす）。予約公開の動画は非公開で上がり、21:00 に YouTube が公開する。公開の数分後に、サムネの入れ直しと固定コメントが自動で行われる。公開15分後に short-thumb-check.yml がショート一覧のサムネ（i.ytimg.com/vi/<ID>/sardefault.jpg）を入れた画像と比べ、違えば入れ直す（checks/<名前>/thumb.md が LOOK のときだけ thumb:<ID> で手で入れ直す）。コメントの固定は、毎日21:23の予定作業「星餓りな 固定コメントの固定」が内蔵ブラウザで行う（手順は tools/pin_comment.md）。
- 通知（PushNotification と SendUserMessage の両方、日本語）：
  「今日の自動ショート：<タイトル>（<選んだ理由1行>）。21:00に公開されます。https://youtube.com/shorts/<ID>　止めたいときは Claude に『動画止めて <ID>』と言うか、YouTube Studio アプリで非公開にしてください。」
- 止める：youtube-upload.yml の video=stop:<ID>。すぐ出す：video=go:<ID>。状態：video=status:<ID>。予約の時刻を変える：video=at:<ID> と publish_at（2026-11-19〜）。変えたら、待っている after-public.yml の実行を止めて、新しい時刻で after-public.yml を動かし直す（古い時刻のままだとコメントが二重になる）。
- channel/shorts_log.csv の1行は short-upload.yml の log で足される（動かなかったときは手で足す）。完成動画と素材のドライブへの移動は、youtube-upload.yml が公開を確かめたあと drive-store.yml を自動で動かす（動いていなければ name=<名前> で手で動かす。media の名前が rina_ を外した名前と違うときは extra=media/<名前>）。

## 5. うまくいかないとき
- 号ができていない／候補が選べない／確認が20:30までに通らない → 投稿しない。理由を通知する。
- 見つけた不具合や改善点は GitHub の Issue（ラベル「AIからの報告」）に書く（tools/README.md「不具合・改善点の報告」）。
