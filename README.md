# シンギュラリティ時計

世界終末時計になぞらえ、技術的特異点（シンギュラリティ）を真夜中0時として、そこまでの残り時間を示すページです。
毎日 20:47（日本時間）に GitHub Actions が Gemini API（Google検索つき）で最新のAI動向を調べ、6つの指標を採点し直して `data.json` を書き換えます。

## ファイル

- `index.html` … 時計のページ（`data.json` を読み込んで表示）
- `data.json` … 針の値・根拠・更新履歴
- `scripts/update.py` … Gemini API を呼んで `data.json` を更新するスクリプト（標準ライブラリのみ）
- `.github/workflows/update.yml` … 毎日の自動実行

## 設定

1. リポジトリの Settings → Secrets and variables → Actions → Secrets に `GEMINI_API_KEY` を登録する。
2. （任意）同じ画面の Variables に `GEMINI_MODEL` を登録するとモデルを変えられる。既定は `gemini-3.5-flash`。
3. Settings → Pages で、Source を「Deploy from a branch」、ブランチを `main` の `/ (root)` にする。
4. Actions タブで「シンギュラリティ時計の針を更新」を開き、Run workflow で一度手動実行して動作を確認する。

## 計算のしかた

到達度 p = 0.20×推論 + 0.20×エージェント + 0.25×自己改善 + 0.15×計算資源 + 0.10×フィジカルAI + 0.10×社会実装（各値は0〜100を/100）。
残り秒数 = 900 × (1 − p)²。1回の更新で各指標が動くのは最大±5まで。

数値は独自の試算で、予言ではありません。
