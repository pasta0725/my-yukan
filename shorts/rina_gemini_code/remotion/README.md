# Remotion で作るショート（1本目：rina_gemini_code、2026-12-30）

いつもと同じ所：台本・事実確認・読み上げ・short_plan.py・締めの話す動画・サムネ・投稿。違うのは画面を描く所だけ。

1. いつもどおり work/plan.js と work/audio.wav、big/hook・big/verdict（tools/big_clip.py）を作る
2. `python3 remotion/prep.py`（画像・音・大きいりなを remotion/public へ）→ `cd remotion && npm ci && node captions.cjs`（字幕の改行。違反0にする）
3. `node render.mjs 0,1.5,3 216` で要所のコマを ../preview/sheet.png に並べて見る（1回7〜25秒）
4. `node render.mjs` で全体（54秒の動画で約3分半、4コア）→ short.mp4 → work の final/ に置いて codex-frame-check と voice-check

- src/kit.tsx＝使い回す部品（りな・吹き出し・字幕・札・動き）、src/Short.tsx＝この1本の場面。次は Short.tsx と prep.py の絵の所だけ書き換える
- short-build.yml は使えない（canvas の short.html 用）。動かすと画面が別物になる
