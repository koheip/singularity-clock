【museへの指示】シンギュラリティ時計を GitHub Pages で公開し、毎日の自動更新を動かす

■ 目的
GitHub のリポジトリ koheip/singularity-clock（https://github.com/koheip/singularity-clock）にある
「シンギュラリティ時計」を一般公開し、Gemini API を使った針の自動更新が毎日動く状態にする。
ファイル（index.html、data.json、scripts/update.py、.github/workflows/update.yml）はすでにアップロード済み。
残っているのは GitHub の設定と動作確認だけ。

■ やること

1. Gemini の APIキーを Secret に登録する
   - リポジトリの Settings → Secrets and variables → Actions → 「New repository secret」を開く。
   - Name: GEMINI_API_KEY
   - Secret: Gemini の APIキー
   - APIキーは松延さん本人に入力してもらうこと。キーをチャットやファイル、コミット、ログに書かないこと。

2. GitHub Pages を有効にする
   - Settings → Pages を開く。
   - Source: 「Deploy from a branch」
   - Branch: main ／ フォルダ: / (root) → Save
   - 数分後、https://koheip.github.io/singularity-clock/ で時計のページが表示されることを確認する。

3. 自動更新を一度手動で実行する
   - Actions タブを開く（Actions を有効にするか聞かれたら有効にする）。
   - 左の一覧から「シンギュラリティ時計の針を更新」を選び、「Run workflow」→ main → 実行。
   - 緑のチェックが付けば成功。data.json に「針を自動更新 YYYY-MM-DD」というコミットが追加されているはず。

4. 公開ページで更新を確認する
   - 1〜2分待ってから https://koheip.github.io/singularity-clock/ を再読み込みする。
   - 「最終自動更新：」の日付が今日になり、各指標の下に根拠の文が出ていればOK。

■ うまくいかないとき
- Actions が赤い×で失敗した場合は、失敗したステップのログの最後の数十行をそのまま松延さんに報告する。
  - 「GEMINI_API_KEY が設定されていません」→ 手順1の Secret 名のつづりを確認する。
  - 「Gemini API エラー 404」などモデル名のエラー → Settings → Secrets and variables → Actions → Variables に
    GEMINI_MODEL を作り、使えるモデル名（例: gemini-2.5-flash）を入れてから再実行する。
  - 「git push」で権限エラー → Settings → Actions → General → Workflow permissions を
    「Read and write permissions」にして再実行する。
- ページが 404 のときは、手順2の設定が保存されているか確認し、数分待つ。

■ 守ること
- リポジトリ内のファイルは書き換えない（上の対処で必要な設定変更だけ行う）。
- APIキーをどこにも書き残さない。
- 終わったら、公開URL・Actions の実行結果（成功／失敗）・今日の針の残り時間を松延さんに報告する。

■ 補足（仕組み）
- 毎日 20:47（日本時間）に GitHub Actions が scripts/update.py を実行する。
- Gemini（Google検索つき）が最新のAIニュースを調べ、6つの指標を0〜100で採点し直す（1回の変化は各±5まで）。
- 結果は data.json に保存され、ページはそれを読み込んで針を表示する。
