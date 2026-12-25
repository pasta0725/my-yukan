# game_B（Codex、2026-12-26-am）

```
OK   game-psplus-catalog-winter  (warnings: sentence 64 chars: 50以上の惑星を巡って仲間のボットを救い、PlayStati; sentence 65 chars: 『真・三國無双 ORIGINS』（コーエーテクモゲームス、P; sentence 75 chars: 『Tales of ARISE – Beyond the D; sentence 88 chars: 『RuneScape: Dragonwilds』（PS5）は; sentence 108 chars: 定番としては『ペルソナ５ ザ・ロイヤル』『Ghost of )
OK   game-amazon-preorder-duskbloods  (warnings: sentence 79 chars: Amazon.co.jpの12月13〜19日の予約数ランキン; sentence 61 chars: プレイヤーは特別な血で超人的な力を得た「黄昏の血族」となり、; sentence 77 chars: 3つとも、早期購入特典としてエモート「舞踏会の一礼」の引き換; sentence 63 chars: 1993年に第1作、1995年に『II』がタイトーからスーパ)
OK   game-snk-200-hiring  (warnings: sentence 63 chars: 開発を支えるQA（品質保証）、ローカライズ（海外向けの翻訳や; sentence 65 chars: SNKのCPO（最高パブリッシング責任者）オザン・コチョール; sentence 88 chars: 最近の話題では、『餓狼伝説 City of the Wolv)
OK   game-konasute-mahjong-fightgirl  (warnings: sentence 68 chars: コナミアーケードゲームスは12月25日、アーケードゲームをス; sentence 68 chars: 12月29日（火）〜31日（木）に東京ビッグサイトで開かれる; sentence 86 chars: 「コナステ」はKONAMIのアーケードゲームをPCやスマホで)
kept 4 of 4
```

AIの返事: ゲームの記事4本を `./game_B.json` に、採否の一覧を `./tmp/choice.md` に書きました。JSON の読み込みチェックは、この環境にシェルがないため実行していません。

- **記事:**
  - PS Plus「ゲームカタログ」の冬のおすすめ13本
  - Amazon予約数ランキング（『ダスクブラッド』が首位）
  - SNKの200人規模の人材募集
  - コナステ版『麻雀ファイトガール』の制作決定
- **画像:** 公式画像（press）は PS Plus の1枚、ニュースサイトの写真（ogp）は他の3本に1枚ずつです。
- **問題点:**
  - 今回は有力な候補が少ないです。『ガンダム ブリッツオーダー』や『プロジェクトG.G.』は `used.txt` と同じ出来事なので外しました。
  - SNKの記事は SNK 提供のタイアップなので、本文にその旨を書いています。
