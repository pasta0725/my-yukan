# ai_A（Codex、2026-12-29-am）

```
OK   ai-models-2026-review  (warnings: sentence 74 chars: 9月発表のOpenAI「GPT-6 Astra」や、Goog; sentence 61 chars: 2月の「Gemini 3.1 Pro」を最後に軽量な「Fla; sentence 73 chars: Anthropic共同創業者のジャック・クラーク氏は10月、)
OK   ai-20dai-job-anxiety-survey  (warnings: sentence 76 chars: 20代向けの転職支援業ツナグバ（東京都千代田区）は、20代の; sentence 63 chars: 職を離れるつもりの81人では、不安の1位は「給料が上がる見込; sentence 74 chars: ツナグバの仲村正俊社長は、若い世代が転職に動くときには、手に)
DROP ai-bank-ai-sales-roleplay: h sections: 2
OK   ai-hitachi-physical-ai-security  (warnings: sentence 61 chars: 例えばスイスの工場で生産に支障が出たとき、AIエージェントが; sentence 71 chars: 日立が9月に公表した自動走行のシミュレーションでは、人と自動; sentence 82 chars: 日立のサイバー専門組織「Cyber CoE」を率いる小岩博明)
kept 3 of 4
```

AIの返事: `./ai_A.json` に ai の4本を書きました。

- AI主要3社が2026年に主要モデルを40回発表した振り返り（ITmedia AI+）
- 20代ホワイトカラーの44.4％がAIで仕事を失う不安を持つという調査（ITmedia NEWS）
- 第二地銀協会のAI営業ロープレ大会、609人が参加（ITmedia NEWS）
- 日立がAIで動かす設備の停止リスクに備える守りを強化（ITmedia AI+）

各記事に OGP 画像を1枚ずつ付けており、公式画像はありません。JSON の形式チェックは、シェルがないため実行していません。

課題が2つあります。

- **候補の少なさ:** 担当候補のうち、Claude 3D Builds、Muse Network、Gemini の暗号制限は `used.txt` と同じ出来事なので外しました。ITmedia の kn 系記事は本文が取得できていません。
- **日立の記事:** 本文は1ページ目だけなので、Sakana AI との提携の中身は書いていません。

不採用の理由は `./tmp/choice.md` にあります。
