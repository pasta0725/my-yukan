# ec_A（Codex、2026-12-29-am）

```
OK   ec-shopserve-stop
OK   ec-rakuten-hatsuuri-2027  (warnings: sentence 66 chars: 1月1日0時から3日23時59分までの「新春ポイントアップ祭; sentence 61 chars: 「Rakuten Fashion THE SALE 2027; title 33 chars)
OK   ec-amazon-disaster-shipping  (warnings: title 33 chars)
kept 3 of 3
```

AIの返事: 3本を `./ec_A.json` に書きました（ショップサーブ停止、楽天の初売り、Amazonの災害時出荷遅延対策）。JSON の検査コマンドは実行していません。

- **候補が3本まで:** 担当カテゴリで条件を満たす候補が3本しかなく、4本目は出していません。他は、used.txt の既出と同じ出来事、`other_A` や `ai` の担当、本文がない記事、内容の薄い記事でした。理由は `./tmp/choice.md` に書いてあります。
- **画像:** 3本とも、記事の OG_IMAGE をニュースサイトの写真（ogp）1枚だけ付けました。公式ページは今回のフォルダにありません。
- **Amazon の記事:** コンサル会社アグザルファの寄稿記事です。リードにそのことを書きました。
